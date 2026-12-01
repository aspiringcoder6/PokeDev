Merge only the PR in the supplied repository and candidate.

1. Recheck the PR number, exact head SHA, expected base branch, and merge readiness immediately before the operation.
2. Use GitHub's conditional merge with the supplied expected head SHA. Stop if the head or base changed, protections prevent the merge, or GitHub rejects the request. Keep the repository protections in force and leave a rejected merge for the caller to handle.
3. Use GitHub's response as the source of truth. Return the actual merge commit SHA on success and an empty string on failure.

Return `merged` (boolean) and `commit_sha` (string).
