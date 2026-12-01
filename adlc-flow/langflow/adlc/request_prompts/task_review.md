Review this task independently using the candidate PR and the supplied revision.

1. Confirm the repository, PR, base branch, and exact head SHA in GitHub. Inspect this task's diff from `previous_candidate`, or from the PR's base for the first task.
2. Compare the change with the task plan and relevant acceptance criteria. Check correctness, regressions, and available test or CI evidence. Use repository evidence to reach your own conclusion.
3. If it fails, describe each blocking issue with its location, observable impact, and the fix or check the implementer should do next. Keep comments on the supplied task and keep all operations read-only.

Return `passed` (boolean), `head_sha` (full SHA string), and `feedback` (nonempty string). Pass only after verifying the supplied revision, criteria, and checks. If the revision cannot be verified, return `passed: false`, use the requested SHA to identify the failed review, and explain what could not be verified.
