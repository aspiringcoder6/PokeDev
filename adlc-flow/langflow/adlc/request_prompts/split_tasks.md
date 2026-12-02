Split the implementation plan into independently verifiable tasks.

1. Keep a single task for a small change. For broader work, keep related code and verification together, put prerequisites first, and give each task one concrete deliverable with its own completion check.
2. Write a standalone breakdown. Start with a fenced `flow` diagram of the real task dependencies. Use the same short label for a task wherever it appears and number it according to the order of the `tasks` array. Draw separate paths for independent lines of work. For a single task, show its deliverable and verification in one path.
3. Under the diagram, list each task's deliverable, prerequisite tasks, and completion check. Include dependencies only when there is a real prerequisite.

Return exactly `breakdown` (Markdown string containing the diagram) and `tasks` (nonempty array of up to 20 task description strings in implementation order).
