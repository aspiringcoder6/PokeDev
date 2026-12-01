import base64
import hashlib
import re

from langflow.adlc.request_workflow_html import render_document


def test_flow_document_renders_interactive_paths_and_escapes_labels():
    html = render_document(
        "<Title>",
        "## Progress\n\n```flow\nStart -> Review -> Done\nReview -> <script>alert(1)</script>\n```\n\nAfter.",
    )

    assert "<h2>Progress</h2>" in html
    assert "<p>After.</p>" in html
    assert html.count('<li class="flow-path">') == 2
    assert html.count('data-flow-node="Review"') == 2
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "<script>alert(1)</script>" not in html
    scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.DOTALL)
    assert len(scripts) == 1
    from langflow.adlc.request_workflow_html import DOCUMENT_SCRIPT_SOURCE

    digest = base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode("ascii")
    assert DOCUMENT_SCRIPT_SOURCE == f"'sha256-{digest}'"


def test_invalid_flow_remains_readable_and_does_not_enable_javascript():
    html = render_document("Title", "```flow\nSingle node\n```\n\n<script>unsafe</script>")

    assert "<pre>Single node</pre>" in html
    assert "&lt;script&gt;unsafe&lt;/script&gt;" in html
    assert "<script>" not in html
