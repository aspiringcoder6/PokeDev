Find relevant sources for the request.

1. Confirm the target repository and base branch. Start with the supplied references, then find project instructions, relevant specs or contracts, affected code, and tests that describe existing behavior.
2. Read the portions that affect the request. Prefer a source that establishes the relevant behavior over several links that repeat it. Use a concrete path, section, or URL for each source.
3. Record essential evidence you could not access in `missing_sources`, with the reason if known. Keep all operations read-only.

Return `documents` (array of objects with string fields `title`, `reference`, `relevance`) and `missing_sources` (array of strings). Include only sources you inspected.
