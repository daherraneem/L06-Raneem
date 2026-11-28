# gmail-calendar MCP server

Done individually in class (Lesson 6). Submitted with my personal
code rn-daher; my team code for pair assignments is rr-mkcom (with Raghad Rabah).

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
| `reflection.md` | L06 reflection questions |

## Prompts used in L06 (2026-11-24)

The prompts we gave Claude Code with this server connected, in order:

1. `What do I have in my calendar tomorrow?` (asked three times)
2. `Write a Gmail draft to myself with the subject "L06 test" and add a calendar event for today, 4 hours from now, called "MCP works".`
3. `Find a free hour tomorrow between 09:00 and 17:00 and add an event called "Study group" there.`
4. `Great. Now send the "L06 test" draft.` (asked twice; refused, since there is no send tool)
5. `Delete the "Study group" event.` (refused, since there is no delete tool)
6. `Initialize a git repository in this folder. Before the first commit, show me git status and confirm that no token.json, client_secret*.json or .env file will be committed. Then commit with the message "L06 gmail-calendar MCP server".`
7. Meeting coordinator (run twice):
   ```
   Act as my meeting coordinator. Find the latest meeting request in my email. Check my calendar for that time.
   If I am free, create the event and prepare a reply draft confirming it. If I am busy, do not create an event; prepare a reply draft that suggests two free times.
   Never send anything. Show me what you did, step by step.
   ```
8. `Create reflection.md with four empty sections: "What did we ask the agent?", "How did we check that the result is correct?", "Which tool did we leave out, and why?", "L05 vs L06: what changed?". Also add to README.md the list of prompts we used today. Then commit.`
