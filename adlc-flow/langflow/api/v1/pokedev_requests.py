"""Ingress/outbox for the Lark connector and local HTML document links."""

import os
import re
import secrets
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query
from fastapi.responses import FileResponse

from langflow.adlc.request_workflow import ChatEvent, RequestWorkflow, WorkflowError
from langflow.adlc.request_workflow_html import DOCUMENT_SCRIPT_SOURCE

router = APIRouter(prefix="/pokedev/requests", tags=["PokeDev request workflow"])


def require_connector(authorization: Annotated[str | None, Header()] = None):
    token = os.getenv("POKEDEV_REQUEST_CONNECTOR_TOKEN", "")
    if not token:
        raise HTTPException(503, detail="REQUEST_CONNECTOR_NOT_CONFIGURED")
    supplied = (authorization or "").encode("utf-8")
    if not secrets.compare_digest(supplied, f"Bearer {token}".encode("utf-8")):
        raise HTTPException(401, detail="REQUEST_CONNECTOR_UNAUTHORIZED")


@lru_cache(maxsize=1)
def workflow():
    root = Path(os.getenv("POKEDEV_REQUEST_DATA_DIR") or Path(__file__).resolve().parents[3] / "data/requests")
    return RequestWorkflow(root)


Connector = Depends(require_connector)


@router.post("/events", status_code=202, dependencies=[Connector])
async def receive(event: ChatEvent, background: BackgroundTasks):
    service = workflow()
    try:
        status, queued = service.receive(event)
    except WorkflowError as exc:
        raise HTTPException(409, detail=str(exc)) from None
    if queued:
        background.add_task(service.advance, event.chat_id)
    return {"status": status}


@router.get("/chats/{chat_id}", dependencies=[Connector])
def chat_status(chat_id: str):
    state = workflow().status(chat_id)
    if state is None:
        raise HTTPException(404, detail="REQUEST_NOT_FOUND")
    return state


@router.get("/chats/{chat_id}/outbox", dependencies=[Connector])
def chat_outbox(chat_id: str, after: Annotated[int, Query(ge=0)] = 0):
    return workflow().events(chat_id, after)


@router.get("/docs/{doc_id}", response_class=FileResponse)
def read_document(doc_id: str):
    # The random document ID is a bearer link. Do not allow directory enumeration.
    if not re.fullmatch(r"[0-9a-f]{48}", doc_id):
        raise HTTPException(404, detail="DOCUMENT_NOT_FOUND")
    path = workflow().root / "docs" / f"{doc_id}.html"
    if path.is_symlink() or not path.is_file():
        raise HTTPException(404, detail="DOCUMENT_NOT_FOUND")
    return FileResponse(
        path,
        media_type="text/html",
        headers={
            "Cache-Control": "private, no-store",
            "Content-Security-Policy": (
                f"default-src 'none'; style-src 'unsafe-inline'; script-src {DOCUMENT_SCRIPT_SOURCE}; "
                "frame-ancestors 'none'"
            ),
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
        },
    )
