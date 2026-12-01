import json
from pathlib import Path

import pytest

from langflow.adlc.request_workflow import ChatEvent, RequestWorkflow
from langflow.adlc.request_workflow_prompts import workflow_prompt


@pytest.mark.parametrize(
    "stage", ["sources", "spec", "plan", "task_plan", "implement", "task_review", "review", "merge"],
)
def test_workflow_loads_stage_and_shared_markdown(stage):
    folder = Path(workflow_prompt.__code__.co_filename).with_name("request_prompts")
    instruction = (folder / f"{stage}.md").read_text(encoding="utf-8").strip()
    shared = (folder / "shared.md").read_text(encoding="utf-8").strip()
    context = '{"request": {"title": "Tài liệu"}}'

    assert workflow_prompt(stage, context) == f"{instruction}\n\n{shared}\n\n{context}"


@pytest.mark.asyncio
@pytest.mark.parametrize("accepted_on", [1, 2, None])
async def test_task_review_retries_with_feedback_and_blocks_at_limit(tmp_path, accepted_on):
    implementations = []
    reviews = []
    final_reviews = []

    async def implementer(prompt, cwd):
        assert cwd.parent.name == "workspaces"
        instruction, payload = prompt.rsplit("\n\n", 1)
        context = json.loads(payload)
        if instruction.startswith("Find relevant"):
            reply = {"documents": [], "missing_sources": []}
        elif instruction.startswith("Write the specification"):
            reply = {"spec": "Document the export format.", "questions": []}
        elif instruction.startswith("Write a concrete"):
            reply = {"plan": "Update documentation.", "tasks": ["Update README"]}
        elif instruction.startswith("Plan this one task"):
            reply = {"plan": "Document CSV export in README.", "approval_required": False, "reason": "Docs only"}
        elif instruction.startswith("Implement only"):
            implementations.append(context)
            reply = {
                "summary": "Updated README", "checks": ["Verified example"], "passed": True,
                "pull_request": 7, "head_sha": str(len(implementations)) * 40,
            }
        elif instruction.startswith("Review the actual"):
            final_reviews.append(context)
            reply = {"mergeable": True, "approval_required": True, "reason": "Needs owner approval"}
        else:
            raise AssertionError("Unexpected implementer prompt")
        return json.dumps(reply)

    async def reviewer(prompt, cwd):
        assert cwd.parent.name == "review-workspaces"
        _, payload = prompt.rsplit("\n\n", 1)
        context = json.loads(payload)
        assert "implementation" not in context
        assert "review_feedback" not in context
        reviews.append(context)
        passed = len(reviews) == accepted_on
        return json.dumps({
            "passed": passed, "head_sha": context["candidate"]["head_sha"],
            "feedback": "Looks good" if passed else "Document the header row.",
        })

    async def turn(prompt, cwd):
        if cwd.parent.name == "review-workspaces":
            return await reviewer(prompt, cwd)
        return await implementer(prompt, cwd)

    workflow = RequestWorkflow(tmp_path, turn=turn)
    workflow.receive(ChatEvent(
        event_id="event", chat_id="chat", sender_id="owner", kind="request",
        request={"title": "Export", "requirement": "Document CSV export.", "repository": "owner/repo"},
    ))
    await workflow.advance("chat")

    assert len(implementations) == len(reviews) == (accepted_on or 3)
    assert implementations[0]["candidate"] is None
    for attempt, context in enumerate(implementations[1:], start=1):
        assert context["candidate"] == {"pull_request": 7, "head_sha": str(attempt) * 40}
        assert context["review_feedback"] == "Document the header row."
    status = workflow.status("chat")
    if accepted_on:
        assert status["status"] == "waiting_approval"
        assert final_reviews[0]["candidate"]["head_sha"] == str(accepted_on) * 40
    else:
        assert status["status"] == "blocked"
        assert status["gate"] is None
        assert final_reviews == []
        assert workflow.events("chat", 0)[-1]["task_review"]["attempt"] == 3
