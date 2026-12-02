Implement only this task against the confirmed spec and task plan.

1. Inspect the target and its project rules. If a candidate exists, verify it belongs to the target repository and continue on its existing branch and PR at the supplied head. For the first task, create the request's candidate branch and PR from the named base branch.
2. When `review_feedback` is supplied, verify each reported issue against the code and address the findings within this task's scope. Preserve earlier accepted changes.
3. Make the smallest complete change and run the relevant checks. Record what actually ran and its result. Report incomplete or failed checks with `passed: false`.
4. Commit the task changes and push the candidate branch to the target GitHub repository using the configured GitHub App access. Use a normal push and keep the base branch protected. Open the PR after the first push, or keep the same PR for subsequent tasks and review fixes.
5. Read the actual PR number and full head SHA back from GitHub. Confirm that the PR head matches the commit you pushed and the PR targets the requested base. If push or PR verification fails, surface the failure and avoid reporting an invented PR or revision. Leave merge to its own stage.

Return `summary` (string), `checks` (array of strings), `passed` (boolean), `pull_request` (integer), and `head_sha` (full SHA string).
