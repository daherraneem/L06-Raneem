"""Load Google credentials from the folder named in GOOGLE_PRIVATE_DIR.

The files stay in that folder. They are never copied into this project, never
printed, and this module never opens a browser. If the token is expired it is
refreshed and written back to the same token.json.
"""

from __future__ import annotations

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

PROJECT_DIR = Path(__file__).resolve().parent
SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]


def private_dir() -> Path:
    value = os.environ.get("GOOGLE_PRIVATE_DIR")
    if not value:
        raise RuntimeError(
            "GOOGLE_PRIVATE_DIR is not set. Point it at the folder that holds "
            "client_secret*.json and token.json."
        )
    path = Path(value).expanduser().resolve()
    if not path.is_dir():
        raise RuntimeError(f"GOOGLE_PRIVATE_DIR does not exist: {path}")
    if path == PROJECT_DIR or PROJECT_DIR in path.parents:
        raise RuntimeError("GOOGLE_PRIVATE_DIR must be outside the project folder.")
    return path


def load_credentials() -> Credentials:
    token = private_dir() / "token.json"
    if not token.exists():
        raise RuntimeError(
            f"{token} not found. Sign in once with last week's auth_setup.py; "
            "this server never opens a browser."
        )
    creds = Credentials.from_authorized_user_file(str(token), SCOPES)
    if creds.valid:
        return creds
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token.write_text(creds.to_json(), encoding="utf-8")  # same file, in place
        return creds
    raise RuntimeError(
        f"The token in {token} is invalid and cannot be refreshed. "
        "Sign in again with auth_setup.py."
    )


def gmail_service():
    return build("gmail", "v1", credentials=load_credentials(), cache_discovery=False)


def calendar_service():
    return build("calendar", "v3", credentials=load_credentials(), cache_discovery=False)
