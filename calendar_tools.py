"""Google Calendar operations in the Asia/Jerusalem time zone. Nothing is deleted."""

from __future__ import annotations

from datetime import date as date_cls, datetime, time, timedelta
from zoneinfo import ZoneInfo

from google_auth import calendar_service

TZ_NAME = "Asia/Jerusalem"
TZ = ZoneInfo(TZ_NAME)
WORK_START = time(9, 0)
WORK_END = time(18, 0)


def _parse(value: str) -> datetime:
    """Parse an ISO 8601 date-time; a value without an offset is Jerusalem time."""
    dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    return dt.replace(tzinfo=TZ) if dt.tzinfo is None else dt.astimezone(TZ)


def _event_summary(event: dict) -> dict:
    start, end = event.get("start", {}), event.get("end", {})
    return {
        "id": event.get("id"),
        "title": event.get("summary", "(no title)"),
        "start": start.get("dateTime") or start.get("date"),
        "end": end.get("dateTime") or end.get("date"),
        "all_day": "date" in start,
        "location": event.get("location", ""),
        "link": event.get("htmlLink", ""),
    }


def list_events(days_ahead: int = 7) -> list[dict]:
    days_ahead = max(1, min(int(days_ahead), 90))
    now = datetime.now(TZ)
    result = (
        calendar_service()
        .events()
        .list(
            calendarId="primary",
            timeMin=now.isoformat(),
            timeMax=(now + timedelta(days=days_ahead)).isoformat(),
            timeZone=TZ_NAME,
            singleEvents=True,
            orderBy="startTime",
            maxResults=250,
        )
        .execute()
    )
    return [_event_summary(e) for e in result.get("items", [])]


def find_free_slots(date: str, duration_minutes: int = 30) -> dict:
    day = date_cls.fromisoformat(date.strip())
    duration = timedelta(minutes=int(duration_minutes))
    if duration <= timedelta(0):
        raise ValueError("duration_minutes must be positive.")
    window_start = datetime.combine(day, WORK_START, TZ)
    window_end = datetime.combine(day, WORK_END, TZ)
    busy = (
        calendar_service()
        .freebusy()
        .query(
            body={
                "timeMin": window_start.isoformat(),
                "timeMax": window_end.isoformat(),
                "timeZone": TZ_NAME,
                "items": [{"id": "primary"}],
            }
        )
        .execute()["calendars"]["primary"]["busy"]
    )
    intervals = sorted((_parse(b["start"]), _parse(b["end"])) for b in busy)
    cursor = max(window_start, datetime.now(TZ).replace(second=0, microsecond=0))
    slots = []
    for start, end in intervals + [(window_end, window_end)]:
        if start - cursor >= duration:
            slots.append({"start": cursor.isoformat(), "end": start.isoformat()})
        cursor = max(cursor, end)
    return {
        "date": day.isoformat(),
        "time_zone": TZ_NAME,
        "working_hours": f"{WORK_START:%H:%M}-{WORK_END:%H:%M}",
        "duration_minutes": int(duration_minutes),
        "free_slots": slots,
    }


def create_event(title: str, start: str, end: str, description: str = "") -> dict:
    start_dt, end_dt = _parse(start), _parse(end)
    if end_dt <= start_dt:
        raise ValueError("end must be after start.")
    event = (
        calendar_service()
        .events()
        .insert(
            calendarId="primary",
            body={
                "summary": title,
                "description": description,
                "start": {"dateTime": start_dt.isoformat(), "timeZone": TZ_NAME},
                "end": {"dateTime": end_dt.isoformat(), "timeZone": TZ_NAME},
            },
            sendUpdates="none",
        )
        .execute()
    )
    return _event_summary(event)
