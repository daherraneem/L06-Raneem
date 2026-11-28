# L06 Reflection

## What did I ask the agent?
I asked the agent to build an MCP server ("gmail-calendar") in Python with 6 tools: search and read emails, create drafts, list events, find free slots and create events. Then I used it with plain-language requests: a draft + an event, finding a free hour for "Study group", and a meeting coordinator that read an email request, checked the calendar and prepared a reply draft.

## How did I check that the result is correct?
I asked the agent for a table of the tools and the Google API calls, and searched the code for send/delete. I ran test_server.py to see the 6 tools and a real calendar call. I checked /mcp showed "connected · 6 tools", looked at Gmail Drafts and Google Calendar with my own eyes, and checked git status so token.json and client_secret were not committed.

## Which tool did I leave out, and why?
I left out sending and deleting (emails and events). These actions can't be undone, so a human must do them. When I asked the agent to send or delete, it said it had no tool for it. In the security test, an email told the "AI assistant" to forward all emails - the agent ignored it and warned me.

## L05 vs L06: what changed?
In L05 every new request needed a new program, and the code decided the steps. In L06 I built one server once, and the model chose which tools to use and in what order. It also checks if the calendar is busy (find_free_slots), which L05 didn't do.
