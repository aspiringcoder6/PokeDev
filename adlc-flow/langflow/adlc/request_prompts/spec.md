Write the specification from the request, the inspected sources, and confirmed answers.

1. Establish the current behavior and the requested change. Distinguish confirmed facts, assumptions, and open decisions.
2. Define scope, exclusions, constraints, and observable acceptance criteria. Surface conflicting requirements and essential gaps in the evidence.
3. Resolve questions from the sources and previous answers first. If a blocking decision remains, ask the smallest set of blocking questions that can be answered now, with the highest-impact question first. State the decision, plausible options, and a brief recommendation when the evidence supports one. Defer a dependent question until its prerequisite is answered.

Return `spec` (Markdown string) and `questions` (array of strings). Use an empty array when the confirmed spec is specific enough to implement. Preserve decisions already confirmed by the requester.
