"""Backend-owned execution of one request per Lark chat."""

import asyncio
import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from langflow.adlc.request_workflow_html import has_flow_diagram, render_document
from langflow.adlc.request_workflow_prompts import workflow_prompt

SHA = re.compile(r"[0-9a-f]{40}")
MAX_TASK_REVIEW_ROUNDS = 3
_VISUAL_FIELDS = {"plan": "plan", "split_tasks": "breakdown", "task_plan": "plan"}


class RequestInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    requirement: str = Field(min_length=1, max_length=30000)
    repository: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", max_length=200)
    base_branch: str = Field(default="main", min_length=1, max_length=200)
    references: list[str] = Field(default_factory=list, max_length=40)


class ChatEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(min_length=1, max_length=200)
    chat_id: str = Field(min_length=1, max_length=200)
    sender_id: str = Field(min_length=1, max_length=200)
    kind: Literal["request", "clarification", "approval", "rejection"]
    request: RequestInput | None = None
    gate_id: str | None = None
    answer: str | None = Field(default=None, max_length=12000)


class AgentReply(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_max_length=30000)


class Source(AgentReply):
    title: str
    reference: str
    relevance: str


class Sources(AgentReply):
    documents: list[Source] = Field(max_length=40)
    missing_sources: list[str] = Field(max_length=40)


class Spec(AgentReply):
    spec: str = Field(min_length=1)
    questions: list[str] = Field(max_length=12)


class Plan(AgentReply):
    plan: str = Field(min_length=1)


class TaskBreakdown(AgentReply):
    breakdown: str = Field(min_length=1)
    tasks: list[str] = Field(min_length=1, max_length=20)


class TaskPlan(AgentReply):
    plan: str = Field(min_length=1)
    approval_required: bool
    reason: str = Field(min_length=1)


class Implementation(AgentReply):
    summary: str
    checks: list[str] = Field(max_length=40)
    passed: bool
    pull_request: int = Field(gt=0)
    head_sha: str = Field(pattern=r"^[0-9a-f]{40}$")


class Review(AgentReply):
    mergeable: bool
    approval_required: bool
    reason: str


class TaskReview(AgentReply):
    passed: bool
    head_sha: str = Field(pattern=r"^[0-9a-f]{40}$")
    feedback: str = Field(min_length=1)


class Merge(AgentReply):
    merged: bool
    commit_sha: str


class WorkflowError(Exception):
    pass


async def kiro_turn(prompt: str, cwd: Path) -> str:
    from langflow.adlc.kiro import run_prompt

    agent = os.getenv("POKEDEV_REQUEST_KIRO_AGENT", "").strip()
    if not agent:
        raise WorkflowError("KIRO_AGENT_NOT_CONFIGURED")
    response = await run_prompt(prompt, cwd=cwd, agent=agent, session_id=None)
    if response.stop_reason != "end_turn":
        raise WorkflowError("AGENT_TURN_INCOMPLETE")
    return response.text


class RequestWorkflow:
    def __init__(self, root: Path, turn=kiro_turn):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.turn = turn
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS requests (chat TEXT PRIMARY KEY, state TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS received (event TEXT PRIMARY KEY, chat TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS outgoing (
                    seq INTEGER PRIMARY KEY AUTOINCREMENT, chat TEXT NOT NULL, payload TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS outgoing_chat_cursor ON outgoing(chat, seq);
            """)

    def connect(self):
        return sqlite3.connect(self.root / "workflow.sqlite3", timeout=10)

    @staticmethod
    def load(db, chat):
        row = db.execute("SELECT state FROM requests WHERE chat=?", (chat,)).fetchone()
        return json.loads(row[0]) if row else None

    @staticmethod
    def save(db, chat, state, message=None, **payload):
        db.execute("INSERT OR REPLACE INTO requests VALUES (?, ?)", (chat, json.dumps(state, ensure_ascii=False)))
        if message:
            db.execute(
                "INSERT INTO outgoing(chat, payload) VALUES (?, ?)",
                (chat, json.dumps({"message": message, "status": state["status"], **payload}, ensure_ascii=False)),
            )

    def receive(self, event: ChatEvent):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            previous = db.execute("SELECT chat FROM received WHERE event=?", (event.event_id,)).fetchone()
            if previous:
                if previous[0] != event.chat_id:
                    raise WorkflowError("EVENT_CHAT_MISMATCH")
                status = self.load(db, event.chat_id)["status"]
                return status, status == "queued"
            state = self.load(db, event.chat_id)
            if event.kind == "request":
                if state is not None or event.request is None:
                    raise WorkflowError("REQUEST_ALREADY_EXISTS_OR_MISSING")
                state = {
                    "id": secrets.token_hex(16), "creator": event.sender_id, "status": "queued",
                    "stage": "sources", "request": event.request.model_dump(), "answers": [],
                    "documents": [], "task_results": [], "gate": None,
                }
                message = "Đã nhận hồ sơ. Đang tìm tài liệu liên quan."
            else:
                gate = state.get("gate") if state else None
                if not gate or gate["id"] != event.gate_id or state["creator"] != event.sender_id:
                    raise WorkflowError("GATE_REPLY_NOT_AUTHORIZED")
                if state["status"] == "waiting_clarification" and event.kind == "clarification":
                    if not event.answer or not event.answer.strip():
                        raise WorkflowError("CLARIFICATION_ANSWER_REQUIRED")
                    state["answers"].append({"questions": gate["questions"], "answer": event.answer})
                    state.update(status="queued", gate=None, stage="spec")
                    message = "Đã nhận câu trả lời. Đang cập nhật spec."
                elif state["status"] == "waiting_approval" and event.kind in {"approval", "rejection"}:
                    approved = event.kind == "approval"
                    state.update(status="queued" if approved else "rejected", gate=None, stage="merge")
                    message = "Đã nhận phê duyệt. Đang xử lý merge." if approved else "Đã từ chối merge."
                else:
                    raise WorkflowError("GATE_REPLY_KIND_MISMATCH")
            db.execute("INSERT INTO received VALUES (?, ?)", (event.event_id, event.chat_id))
            self.save(db, event.chat_id, state, message)
            return state["status"], state["status"] == "queued"

    def status(self, chat):
        with closing(self.connect()) as db:
            state = self.load(db, chat)
        if not state:
            return None
        return {key: state[key] for key in ("id", "stage", "status", "gate", "documents")}

    def events(self, chat, after):
        with closing(self.connect()) as db:
            rows = db.execute(
                "SELECT seq, payload FROM outgoing WHERE chat=? AND seq>? ORDER BY seq LIMIT 100", (chat, after)
            ).fetchall()
        return [{"seq": seq, **json.loads(payload)} for seq, payload in rows]

    def report(self, chat, state, message, **payload):
        with closing(self.connect()) as db, db:
            self.save(db, chat, state, message, **payload)

    def document(self, state, title, body):
        doc_id = secrets.token_hex(24)
        folder = self.root / "docs"
        folder.mkdir(exist_ok=True)
        target = folder / f"{doc_id}.html"
        with target.open("x", encoding="utf-8") as file:
            file.write(render_document(title, body))
        ref = {"title": title, "path": f"/api/v1/pokedev/requests/docs/{doc_id}"}
        state["documents"].append(ref)
        return ref

    async def ask(self, state, stage, model, **context):
        is_task_review = stage == "task_review"
        workspace = self.root / ("review-workspaces" if is_task_review else "workspaces") / state["id"]
        workspace.mkdir(parents=True, exist_ok=True)
        data = {"request": state["request"], **context}
        payload = json.dumps(data, ensure_ascii=False)
        prompt = workflow_prompt(stage, payload)
        field = _VISUAL_FIELDS.get(stage)
        for _attempt in range(2):
            reply = (await self.turn(prompt, workspace)).strip()
            if reply.startswith("```json\n") and reply.endswith("```"):
                reply = reply[8:-3].strip()
            result = model.model_validate_json(reply)
            if field is None or has_flow_diagram(getattr(result, field)):
                return result
            correction = f"Include a renderable flow diagram in the {field} field using the fenced flow format."
            prompt = workflow_prompt(stage, f"{correction}\n\n{payload}")
        raise WorkflowError("PLANNING_DIAGRAM_MISSING")

    async def implement_task(self, chat, state, task, plan, label):
        previous_candidate = state.get("candidate")
        feedback = None
        for attempt in range(1, MAX_TASK_REVIEW_ROUNDS + 1):
            state["stage"] = "implement"
            self.report(chat, state, f"Đang triển khai task {label}, lượt {attempt}.")
            candidate = state.get("candidate")
            result = await self.ask(
                state, "implement", Implementation, spec=state["spec"], task=task, task_plan=plan,
                candidate=candidate, review_feedback=feedback,
            )
            if candidate and result.pull_request != candidate["pull_request"]:
                raise WorkflowError("TASK_RESULT_REJECTED")
            state["candidate"] = {"pull_request": result.pull_request, "head_sha": result.head_sha}
            state["stage"] = "task_review"
            self.report(chat, state, f"Đang review task {label}, lượt {attempt}.", candidate=state["candidate"])
            review = await self.ask(
                state, "task_review", TaskReview, spec=state["spec"], task=task, task_plan=plan,
                candidate=state["candidate"], previous_candidate=previous_candidate,
            )
            if review.head_sha != result.head_sha:
                raise WorkflowError("TASK_REVIEW_REVISION_MISMATCH")
            passed = review.passed and result.passed and bool(result.checks)
            feedback = review.feedback
            if not result.passed or not result.checks:
                feedback += "\nComplete the missing or failing implementation checks and report their results."
            report = {"attempt": attempt, "head_sha": review.head_sha, "passed": passed, "feedback": feedback}
            if passed:
                state["task_results"].append(result.model_dump())
                self.report(chat, state, f"Đã hoàn thành task {label}.", candidate=state["candidate"], task_review=report)
                return True
            if attempt < MAX_TASK_REVIEW_ROUNDS:
                self.report(chat, state, f"Task {label} cần sửa theo nhận xét review.", task_review=report)
        state["status"] = "blocked"
        self.report(chat, state, f"Task {label} chưa đạt sau {MAX_TASK_REVIEW_ROUNDS} lượt review.", task_review=report)
        return False

    async def advance(self, chat):
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            state = self.load(db, chat)
            if not state or state["status"] != "queued":
                return
            state["status"] = "running"
            self.save(db, chat, state)
        try:
            await self.run(chat, state)
        except asyncio.CancelledError:
            state["status"] = "merge_unconfirmed" if state["stage"] == "merge" else "blocked"
            self.report(chat, state, "Lượt chạy bị gián đoạn. Cần kiểm tra trạng thái thực tế.")
            raise
        except Exception:
            # A failed turn may already have changed a PR. Do not replay it automatically.
            state["status"] = "merge_unconfirmed" if state["stage"] == "merge" else "blocked"
            self.report(chat, state, "Lượt chạy dừng. Cần kiểm tra bước hiện tại trước khi tiếp tục.")

    async def run(self, chat, state):
        if state["stage"] == "sources":
            sources = await self.ask(state, "sources", Sources)
            state.update(stage="spec", sources=sources.model_dump())
            body = ["## Nguồn đã kiểm tra"]
            body.extend(f"- {doc.title} — {doc.reference} — {doc.relevance}" for doc in sources.documents)
            if sources.missing_sources:
                body.extend(["", "## Nguồn còn thiếu", *(f"- {source}" for source in sources.missing_sources)])
            doc = self.document(state, "Tài liệu liên quan", "\n".join(body))
            self.report(chat, state, "Đã rà nguồn tài liệu. Đang kiểm tra yêu cầu.", document=doc)
        if state["stage"] == "spec":
            spec = await self.ask(state, "spec", Spec, sources=state["sources"], answers=state["answers"])
            state["spec"] = spec.spec
            doc = self.document(state, "Đặc tả yêu cầu", spec.spec)
            if spec.questions:
                gate = {"id": secrets.token_hex(16), "kind": "clarification", "questions": spec.questions}
                state.update(status="waiting_clarification", gate=gate)
                self.report(chat, state, "Cần làm rõ yêu cầu.", gate=gate, document=doc)
                return
            state["stage"] = "plan"
            self.report(chat, state, "Đã chốt spec. Đang lập kế hoạch.", document=doc)
        if state["stage"] == "plan":
            plan = await self.ask(state, "plan", Plan, spec=state["spec"])
            state.update(stage="split_tasks", plan=plan.plan)
            doc = self.document(state, "Kế hoạch triển khai", plan.plan)
            self.report(chat, state, "Đã có kế hoạch tổng.", document=doc)
            breakdown = await self.ask(state, "split_tasks", TaskBreakdown, spec=state["spec"], plan=plan.plan)
            state.update(stage="task_plan", tasks=breakdown.tasks, task_plans=[])
            tasks = "\n".join(f"- {number}. {task}" for number, task in enumerate(breakdown.tasks, 1))
            doc = self.document(state, "Phân rã task", f"{breakdown.breakdown}\n\n## Danh sách task\n\n{tasks}")
            self.report(chat, state, f"Đã phân rã kế hoạch thành {len(breakdown.tasks)} task.", document=doc)
            for number, task in enumerate(breakdown.tasks, 1):
                detail = await self.ask(
                    state, "task_plan", TaskPlan, task=task, task_number=number,
                    tasks=breakdown.tasks, spec=state["spec"], plan=plan.plan,
                )
                state["task_plans"].append(detail.model_dump())
                doc = self.document(
                    state, f"Kế hoạch task {number}",
                    f"## {task}\n\n{detail.plan}\n\n## Đánh giá duyệt\n\n{detail.reason}",
                )
                self.report(chat, state, f"Đã lập kế hoạch task {number}/{len(breakdown.tasks)}.", document=doc)
            for number, (task, detail) in enumerate(zip(breakdown.tasks, state["task_plans"], strict=True), 1):
                if not await self.implement_task(chat, state, task, detail["plan"], f"{number}/{len(breakdown.tasks)}"):
                    return
            state["stage"] = "review"
            self.report(chat, state, "Đang đánh giá PR trước khi merge.")
            review = await self.ask(
                state, "review", Review, spec=state["spec"], candidate=state["candidate"],
                results=state["task_results"],
            )
            doc = self.document(state, "Đánh giá trước khi merge", review.reason)
            if not review.mergeable:
                state["status"] = "blocked"
                self.report(chat, state, "PR chưa đủ điều kiện merge.", document=doc)
                return
            state["stage"] = "merge"
            if review.approval_required or any(task["approval_required"] for task in state["task_plans"]):
                gate = {"id": secrets.token_hex(16), "kind": "approval", **state["candidate"]}
                state.update(status="waiting_approval", gate=gate)
                self.report(chat, state, "Cần duyệt PR trước khi merge.", gate=gate, document=doc)
                return
            self.report(chat, state, "PR đủ điều kiện merge tự động.", document=doc)
        if state["stage"] == "merge":
            result = await self.ask(state, "merge", Merge, candidate=state["candidate"])
            if not result.merged:
                state["status"] = "blocked"
                self.report(chat, state, "GitHub chưa chấp nhận merge.")
                return
            if not SHA.fullmatch(result.commit_sha):
                raise WorkflowError("MERGE_RESULT_UNCONFIRMED")
            state["status"] = "completed"
            self.report(chat, state, "Đã merge PR.", commit_sha=result.commit_sha)
