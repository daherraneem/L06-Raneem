"""gmail-calendar MCP server (stdio).

Tools can search and read Gmail, save drafts, and read and create Google
Calendar events. There is deliberately no tool that sends or deletes anything.
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import calendar_tools
import gmail_tools

mcp = FastMCP("gmail-calendar")


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> list[dict]:
    """Search Gmail with Gmail search syntax (e.g. 'from:alice is:unread newer_than:7d').
    Returns up to max_results (1-50) messages with id, sender, subject, date and snippet."""
    return gmail_tools.search_emails(query, max_results)


@mcp.tool()
def read_email(message_id: str) -> dict:
    """Read one Gmail message by its id (from search_emails): headers and plain-text body."""
    return gmail_tools.read_email(message_id)


@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> dict:
    """Save a new plain-text email as a DRAFT in Gmail. It is never sent;
    the user must review and send it themselves."""
    return gmail_tools.create_draft(to, subject, body)


@mcp.tool()
def list_events(days_ahead: int = 7) -> list[dict]:
    """List events on the primary Google Calendar from now until days_ahead (1-90) days
    ahead, in Asia/Jerusalem time."""
    return calendar_tools.list_events(days_ahead)


@mcp.tool()
def find_free_slots(date: str, duration_minutes: int = 30) -> dict:
    """Find free gaps of at least duration_minutes on a date (YYYY-MM-DD) within
    working hours 09:00-18:00 Asia/Jerusalem, based on the primary calendar."""
    return calendar_tools.find_free_slots(date, duration_minutes)


@mcp.tool()
def create_event(title: str, start: str, end: str, description: str = "") -> dict:
    """Create an event on the primary Google Calendar. start and end are ISO 8601
    date-times (e.g. 2026-11-25T14:00); without an offset they mean Asia/Jerusalem.
    No invitations are sent."""
    return calendar_tools.create_event(title, start, end, description)


if __name__ == "__main__":
    mcp.run(transport="stdio")
