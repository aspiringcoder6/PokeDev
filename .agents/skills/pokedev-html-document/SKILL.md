---
name: pokedev-html-document
description: Prepare readable standalone HTML for a PokeDev requirement specification, implementation plan, task plan, or merge review shared in Lark.
---

# PokeDev HTML document

Use `render_document(title, body)` in `adlc-flow/langflow/adlc/request_workflow_html.py`. Supply plain text with Markdown headings, blank lines between sections, and short bullet lists. The renderer owns escaping, layout, and HTML.

- **Spec** — objective, scope, confirmed decisions, and observable acceptance criteria.
- **Implementation plan** — sequence, dependencies, and how to verify each outcome.
- **Task plan** — affected files, concrete edits, checks, and why review is required if applicable.
- **Merge review** — PR identity, reviewed revision, check results, and review decision.

Store the resulting HTML through the workflow's document writer. Use the returned document path when sharing a link in Lark. Copy the documented outcome into the artifact rather than deriving a workflow decision from HTML.
