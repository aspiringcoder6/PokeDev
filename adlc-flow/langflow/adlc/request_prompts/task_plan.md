Plan this one task against the confirmed spec and the overall plan.

1. State the expected outcome and relevant constraints. Identify the files or components to inspect and change.
2. Describe the smallest complete implementation, dependencies on earlier tasks, and the checks that would prove the task is done.
3. Set `approval_required` for material risk, destructive or irreversible changes, permission changes, migrations, or material uncertainty. Explain the reason in terms of this task.

Return `plan` (Markdown string), `approval_required` (boolean), and `reason` (string).
