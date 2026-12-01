Review the actual candidate PR as a whole before merge.

1. Confirm the target repository, PR, base branch, and exact head SHA. Compare the full PR with the confirmed spec and inspect task check results and the checks required by the repository.
2. Set `mergeable` to false if the revision is unexpected or unverified, the spec is unmet, required checks fail or lack evidence, or another technical merge condition is unmet.
3. Assess whether the remaining risk requires human approval. Explain the evidence and any blocking conditions in a short Markdown summary. Keep all operations read-only.

Return `mergeable` (boolean), `approval_required` (boolean), and `reason` (Markdown string).
