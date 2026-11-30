"""Render local workflow documents as readable, self-contained HTML."""

import re
from html import escape


def render_document(title: str, body: str, language: str = "vi") -> str:
    if language not in {"vi", "en"}:
        raise ValueError("Unsupported document language")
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
    content = "\n".join(sections)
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
</style>
</head>
<body><main><h1>{title}</h1>
{content}
</main></body></html>
"""
