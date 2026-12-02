"""Load a request workflow stage and its shared instructions."""

from pathlib import Path

_PROMPT_DIR = Path(__file__).with_name("request_prompts")
_STAGES = frozenset({"sources", "spec", "plan", "split_tasks", "task_plan", "implement", "task_review", "review", "merge"})


def workflow_prompt(stage: str, context: str) -> str:
    if stage not in _STAGES:
        raise KeyError(stage)
    instruction = (_PROMPT_DIR / f"{stage}.md").read_text(encoding="utf-8").strip()
    shared = (_PROMPT_DIR / "shared.md").read_text(encoding="utf-8").strip()
    return "\n\n".join((instruction, shared, context))
