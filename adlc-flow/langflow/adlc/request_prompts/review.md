Review the actual candidate PR as a whole before merge.

1. Confirm the target repository, PR, base branch, and exact head SHA. Compare the full PR with the confirmed spec and inspect task check results and the checks required by the repository.
2. Use `mergeable` to report technical readiness. Set it to false if the revision is unexpected or unverified, the spec is unmet, required checks fail or lack evidence, or another technical merge condition is unmet.
3. Use `approval_required` for human sign-off. If the PR is technically ready and still needs human approval, return `mergeable: true` and `approval_required: true` so the backend opens the approval gate. The backend collects the approval after this review.
4. Explain the evidence and any technical blockers in a short Markdown summary. Keep all operations read-only.

Return `mergeable` (boolean), `approval_required` (boolean), and `reason` (Markdown string).
