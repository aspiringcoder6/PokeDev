Plan this one task against the confirmed spec and the overall plan.

1. State the expected outcome and relevant constraints. Identify the files or components to inspect and change.
2. Describe the smallest complete implementation, dependencies on earlier tasks, and the checks that would prove the task is done.
3. Set `approval_required` for material risk, destructive or irreversible changes, permission changes, migrations, or material uncertainty. Explain the reason in terms of this task.
4. Begin the plan with a fenced `flow` diagram of this task's execution. Show its real inputs, key changes, verification, and a remediation path when a failed check needs a distinct action. Use the task number and preceding tasks as context for handoffs. Follow the diagram with file-level steps and observable checks.

Return `plan` (Markdown string containing the diagram), `approval_required` (boolean), and `reason` (string).
