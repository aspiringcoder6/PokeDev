"""Render local workflow documents as readable, self-contained HTML."""

import base64
import hashlib
import re
from html import escape


_FLOW_FENCE = re.compile(r"^```flow[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
_FLOW_SCRIPT = """document.querySelectorAll(".flow").forEach((figure) => {
  const nodes = [...figure.querySelectorAll("[data-flow-node]")];
  let selected = null;
  figure.dataset.interactive = "";
  for (const node of nodes) {
    node.disabled = false;
    node.addEventListener("click", () => {
      selected = selected === node.dataset.flowNode ? null : node.dataset.flowNode;
      for (const item of nodes) {
        item.setAttribute("aria-pressed", String(selected === item.dataset.flowNode));
      }
      for (const path of figure.querySelectorAll(".flow-path")) {
        path.classList.toggle("flow-muted", selected !== null &&
          ![...path.querySelectorAll("[data-flow-node]")].some((item) => item.dataset.flowNode === selected));
      }
    });
  }
});"""
_SCRIPT_DIGEST = base64.b64encode(hashlib.sha256(_FLOW_SCRIPT.encode("utf-8")).digest()).decode("ascii")
DOCUMENT_SCRIPT_SOURCE = f"'sha256-{_SCRIPT_DIGEST}'"
_FLOW_CAPTION = {
    "vi": ("Sơ đồ luồng", "Chọn một bước để làm nổi bật các nhánh có bước đó. Chọn lại để hiện tất cả."),
    "en": ("Process flow", "Select a step to highlight its paths. Select it again to show all paths."),
}


def _flow_paths(body: str) -> list[list[str]]:
    paths = [[label.strip() for label in line.split("->")] for line in body.splitlines() if line.strip()]
    if not 1 <= len(paths) <= 12 or any(
        not 2 <= len(path) <= 8 or any(not 1 <= len(label) <= 100 for label in path) for path in paths
    ):
        return []
    return paths


def has_flow_diagram(body: str) -> bool:
    return any(_flow_paths(match[1]) for match in _FLOW_FENCE.finditer(body.replace("\r\n", "\n")))


def _render_flow(body: str, language: str) -> tuple[str, bool]:
    paths = _flow_paths(body)
    if not paths:
        return f"<pre>{escape(body.strip())}</pre>", False
    rows = []
    for path in paths:
        nodes = [
            f'<button type="button" data-flow-node="{escape(label)}" aria-pressed="false" disabled>{escape(label)}</button>'
            for label in path
        ]
        arrows = '<span class="flow-arrow" aria-hidden="true">→</span>'
        rows.append('<li class="flow-path">' + arrows.join(nodes) + "</li>")
    caption, hint = _FLOW_CAPTION[language]
    return (
        f'<figure class="flow"><figcaption>{caption}</figcaption><p class="flow-hint">{hint}</p>'
        f'<ol class="flow-paths">{"".join(rows)}</ol></figure>',
        True,
    )


def _render_prose(body: str) -> list[str]:
    sections = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = block.splitlines()
        if not lines:
            continue
        heading = re.fullmatch(r"#{1,6}\s+(.+)", lines[0])
        if heading:
            sections.append(f"<h2>{escape(heading[1])}</h2>")
            lines = lines[1:]
        if lines and all(re.match(r"^[-*]\s+", line) for line in lines):
            sections.append("<ul>" + "".join(f"<li>{escape(line[2:])}</li>" for line in lines) + "</ul>")
        elif lines:
            sections.append("<p>" + "<br>\n".join(escape(line) for line in lines) + "</p>")
    return sections


def render_document(title: str, body: str, language: str = "vi") -> str:
    if language not in _FLOW_CAPTION:
        raise ValueError("Unsupported document language")
    sections = []
    has_flow = False
    for index, part in enumerate(_FLOW_FENCE.split(body.replace("\r\n", "\n"))):
        if index % 2:
            flow, interactive = _render_flow(part, language)
            sections.append(flow)
            has_flow |= interactive
        else:
            sections.extend(_render_prose(part))
    content = "\n".join(sections)
    script = f"<script>{_FLOW_SCRIPT}</script>" if has_flow else ""
    title = escape(title)
    return f"""<!doctype html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body {{ background:#f3f5f9; color:#182233; font:17px/1.65 system-ui,sans-serif; margin:0; }}
main {{ background:white; border:1px solid #dae1eb; max-width:820px; margin:48px auto; padding:42px 52px; }}
h1 {{ line-height:1.2; margin:0 0 24px; border-bottom:2px solid #2b58a5; padding-bottom:16px; }}
h2 {{ margin:28px 0 8px; font-size:1.2em; }}
p,li {{ overflow-wrap:anywhere; }}
pre {{ background:#f5f7fb; padding:14px; overflow-wrap:anywhere; white-space:pre-wrap; }}
.flow {{ margin:20px 0; padding:16px; background:#f5f8ff; border:1px solid #cbd8eb; border-radius:12px; }}
.flow figcaption {{ font-weight:700; }}
.flow-hint {{ display:none; margin:4px 0 12px; color:#354c69; font-size:.9em; }}
.flow[data-interactive] .flow-hint {{ display:block; }}
.flow-paths {{ list-style:none; padding:0; margin:0; }}
.flow-path {{ display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin-top:10px; }}
.flow-path button {{ background:#fff; color:#223858; border:1px solid #9bb0cf; border-radius:8px; padding:4px 10px; font:inherit; text-align:left; }}
.flow-path button:not(:disabled) {{ cursor:pointer; }}
.flow-path button[aria-pressed="true"] {{ background:#214e8a; color:#fff; border-color:#214e8a; }}
.flow-arrow {{ color:#405c80; font-weight:700; }}
.flow-muted button {{ background:#f1f4f8; color:#465b75; border-style:dashed; }}
</style>
</head>
<body><main><h1>{title}</h1>
{content}
</main>{script}</body></html>
"""
