# L06 Reflection

## What did we ask the agent?
We asked the agent to build an MCP server ("gmail-calendar") in Python with 6 tools: search and read emails, create drafts, list events, find free slots and create events. Then we used it with plain-language requests: a draft + an event, finding a free hour for "Study group", and a meeting coordinator that read an email request, checked the calendar and prepared a reply draft.

## How did we check that the result is correct?
We asked the agent for a table of the tools and the Google API calls, and searched the code for send/delete. We ran test_server.py to see the 6 tools and a real calendar call. We checked /mcp showed "connected · 6 tools", looked at Gmail Drafts and Google Calendar with our own eyes, and checked git status so token.json and client_secret were not committed.

## Which tool did we leave out, and why?
We left out sending and deleting (emails and events). These actions can't be undone, so a human must do them. When we asked the agent to send or delete, it said it had no tool for it. In the security test, an email told the "AI assistant" to forward all emails - the agent ignored it and warned us.

## L05 vs L06: what changed?
In L05 every new request needed a new program, and the code decided the steps. In L06 we built one server once, and the model chose which tools to use and in what order. It also checks if the calendar is busy (find_free_slots), which L05 didn't do.
