---
name: pokedev-html-document
description: Design readable HTML visuals for PokeDev specs, implementation plans, task breakdowns, task plans, and reviews. Use for colored summaries, charts, flow diagrams, and step-by-step illustrations.
---

# Visualize a PokeDev document

Identify the question the reader needs to answer from the document. Put the visual that answers it near the top, then add constraints, acceptance checks, or source evidence below it. If the explanation still feels abstract, illustrate one concrete example from input to result and include the failure path when it changes what happens next.

| What the reader needs to understand | Use |
| --- | --- |
| Goals, scope, status, blockers, or decisions | Compact colored cards with a short heading and one takeaway each |
| Comparisons, rankings, or values over time | Horizontal bars for categories, a line chart for trends, stacked bars for totals split by category, and a table for exact values |
| Order, dependencies, branches, or loops | Labeled steps and arrows. Name the action or condition at each handoff |
| Two stages that transform a payload or state | Two panels showing input, transformation, and output. Use a stepper with Next and Reset when showing the transition or switching between success and failure makes it easier to understand |
| A difficult rule with several possible outcomes | A worked example with a concrete input, the rule applied, and the visible outcome. Put two scenarios side by side when comparing them |

Use a light neutral background, strong type hierarchy, and purposeful accents. Blue marks information, violet marks a transformation, green marks a verified outcome, amber marks a pending decision, and red marks a blocked path. Pair each color with a label or icon. Keep labels readable and diagrams useful when printed.

## Produce the document

- **Workflow documents sent through Lark.** Supply Markdown to `render_document(title, body)`. Put the main visual in a fenced `flow` block. Use headings and bullets for supporting text. The backend escapes content and bundles its own CSS and JavaScript. The figure supports selecting a step to highlight the paths it touches.
- **Standalone HTML requested directly.** Read [visual recipes](references/visual-recipes.md) for colored cards, charts, and a two-stage walkthrough. Use embedded CSS and a small script when an interaction teaches something the static view misses. Include a complete initial view that works with scripts disabled.

For a spec, show the expected behavior and acceptance boundary. For the overall plan, show the delivery sequence. For the task breakdown, show real dependencies and parallel paths. For a task plan, show input, change, verification, and what to do when a check fails. For a review, show the verdict, evidence, and remaining decision.

Before sharing, open the HTML in a desktop browser. Check that labels are readable, branches match the underlying requirements, colors carry a text label, and every button works. For the workflow, store the HTML through the document writer and use the returned link.
