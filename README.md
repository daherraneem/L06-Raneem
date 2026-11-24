# gmail-calendar MCP server

An MCP server (Python, official MCP SDK / FastMCP, stdio transport) that lets an
MCP client work with your Gmail and Google Calendar.

## Tools

| Tool | What it does |
|---|---|
| `search_emails(query, max_results)` | Search Gmail using Gmail search syntax; returns id, sender, subject, date, snippet |
| `read_email(message_id)` | Read one message: headers and plain-text body |
| `create_draft(to, subject, body)` | Save a **draft** in Gmail (never sent) |
| `list_events(days_ahead)` | List upcoming events on the primary calendar |
| `find_free_slots(date, duration_minutes)` | Free gaps on a date, within 09:00–18:00 |
| `create_event(title, start, end, description)` | Create a calendar event (no invitations sent) |

There is **no tool that sends or deletes** anything. All times use the
`Asia/Jerusalem` time zone; a date-time without an offset (e.g. `2026-11-25T14:00`)
is read as Jerusalem time.

## Credentials

The server reuses last week's Google OAuth files. They stay in a private folder
**outside** this project and are never copied here:

```
C:\my-private\
    client_secret_....json
    token.json
```

The server finds that folder through the environment variable `GOOGLE_PRIVATE_DIR`.
It only reads `token.json` (and writes it back in place when it refreshes an
expired token). It never opens a browser and never prints secrets. If
`token.json` is missing or can no longer be refreshed, sign in again once with
last week's `auth_setup.py`, then restart the server.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- Python 3.10 or newer (uv can install it)

## Run it

From this folder, in PowerShell:

```powershell
uv sync
$env:GOOGLE_PRIVATE_DIR = 'C:\my-private'
uv run server.py
```

The server then waits silently for MCP messages on stdin/stdout. That is normal:
it is meant to be started by an MCP client, not used by hand. Press Ctrl+C to stop it.

To try the tools interactively in the MCP Inspector:

```powershell
$env:GOOGLE_PRIVATE_DIR = 'C:\my-private'
uv run mcp dev server.py
```

## Add it to Claude Code

```powershell
claude mcp add gmail-calendar --env GOOGLE_PRIVATE_DIR=C:\my-private -- uv --directory C:\Users\Raneem\AI-Course\L06 run server.py
```

Or, for any client that uses an `mcpServers` JSON config (e.g. Claude Desktop):

```json
{
  "mcpServers": {
    "gmail-calendar": {
      "command": "uv",
      "args": ["--directory", "C:\\Users\\Raneem\\AI-Course\\L06", "run", "server.py"],
      "env": { "GOOGLE_PRIVATE_DIR": "C:\\my-private" }
    }
  }
}
```

## Files

| File | Purpose |
|---|---|
| `server.py` | FastMCP server and tool definitions |
| `gmail_tools.py` | Gmail search, read, draft |
| `calendar_tools.py` | Calendar list, free slots, create |
| `google_auth.py` | Loads and refreshes credentials from `GOOGLE_PRIVATE_DIR` |
| `.gitignore` | Keeps `token.json`, `client_secret*.json`, `credentials.json`, `.env` out of git |
