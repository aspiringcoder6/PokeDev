# Request workflow prompts

The backend reads these Markdown files when it calls Kiro. Each request sends the selected stage, the shared rules, and the JSON input for that stage.

The shared rules describe fenced `flow` blocks for process paths, decisions, and dependencies. The HTML renderer turns these blocks into interactive diagrams.

| Step | Prompt |
| --- | --- |
| 1 | [Find sources](sources.md) |
| 2, 2.5 | [Write the spec and ask for clarification](spec.md) |
| 3 | [Plan the implementation](plan.md) |
| 4 | [Split tasks and map dependencies](split_tasks.md) |
| 5, 5.5 | [Plan the task and assess approval](task_plan.md) |
| 6 | [Implement the task](implement.md) |
| 6.5 | [Review the task](task_review.md) |
| 7 | [Review the candidate PR](review.md) and [merge the candidate](merge.md) |
| All | [Shared rules](shared.md) |
