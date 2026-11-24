"""Gmail operations: search, read, and create drafts. Nothing is sent or deleted."""

from __future__ import annotations

import base64
import html
import re
from email.message import EmailMessage

from google_auth import gmail_service

MAX_BODY_CHARS = 20_000
HEADERS = ["From", "To", "Cc", "Subject", "Date"]


def _headers(payload: dict) -> dict:
    found = {h["name"]: h["value"] for h in payload.get("headers", [])}
    return {name: found[name] for name in HEADERS if name in found}


def _decode(data: str) -> str:
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode(
        "utf-8", errors="replace"
    )


def _find_part(payload: dict, mime_type: str) -> str | None:
    if payload.get("mimeType") == mime_type and payload.get("body", {}).get("data"):
        return _decode(payload["body"]["data"])
    for part in payload.get("parts", []) or []:
        text = _find_part(part, mime_type)
        if text:
            return text
    return None


def _html_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style).*?</\1>", "", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</div>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", "", raw))
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def search_emails(query: str, max_results: int = 10) -> list[dict]:
    max_results = max(1, min(int(max_results), 50))
    service = gmail_service()
    listing = (
        service.users()
        .messages()
        .list(userId="me", q=query, maxResults=max_results)
        .execute()
    )
    results = []
    for item in listing.get("messages", []):
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=item["id"], format="metadata", metadataHeaders=HEADERS)
            .execute()
        )
        results.append(
            {"id": msg["id"], **_headers(msg["payload"]), "snippet": msg.get("snippet", "")}
        )
    return results


def read_email(message_id: str) -> dict:
    msg = (
        gmail_service()
        .users()
        .messages()
        .get(userId="me", id=message_id, format="full")
        .execute()
    )
    payload = msg["payload"]
    body = _find_part(payload, "text/plain")
    if body is None:
        html_body = _find_part(payload, "text/html")
        body = _html_to_text(html_body) if html_body else msg.get("snippet", "")
    truncated = len(body) > MAX_BODY_CHARS
    return {
        "id": msg["id"],
        "thread_id": msg.get("threadId"),
        **_headers(payload),
        "labels": msg.get("labelIds", []),
        "body": body[:MAX_BODY_CHARS],
        "truncated": truncated,
    }


def create_draft(to: str, subject: str, body: str) -> dict:
    message = EmailMessage()
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    draft = (
        gmail_service()
        .users()
        .drafts()
        .create(userId="me", body={"message": {"raw": raw}})
        .execute()
    )
    return {
        "draft_id": draft["id"],
        "message_id": draft["message"]["id"],
        "status": "Draft saved in Gmail. It was NOT sent.",
    }
