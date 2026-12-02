Write a concrete implementation plan from the confirmed spec.

1. Identify the affected components, existing behavior to preserve, and changes in execution order. Ground file or component names in the available evidence. Mark a location as a discovery step when it is still uncertain.
2. Map each acceptance criterion to a concrete verification step. Include compatibility, migration, or rollback details when they apply.
3. Begin the document with a fenced `flow` diagram that shows the delivery sequence from the existing behavior to the final verification. Label steps by the concrete outcome or action, such as Persist audit event or Verify export permissions. Show a decision branch only when it affects this plan.
4. Follow the diagram with a short explanation of the key constraints, the order of changes, and the evidence that will show the work is complete.

Return only `plan` (Markdown string containing the diagram). Task decomposition is handled in the following stage.
