Write a concrete implementation plan from the confirmed spec.

1. Identify the affected components, existing behavior to preserve, and changes in execution order. Ground file or component names in the available evidence. Mark a location as a discovery step when it is still uncertain.
2. Map each acceptance criterion to a concrete verification step. Include compatibility, migration, or rollback details when they apply.
3. Split by independently verifiable outcomes when useful. Keep related code and verification together, put dependencies first, and use one task for a small change.

Return `plan` (Markdown string) and `tasks` (nonempty array of task description strings in implementation order).
