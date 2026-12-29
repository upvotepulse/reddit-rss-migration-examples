# 04 — Hosted Streamable HTTP MCP Client Configs

Connect Claude Desktop, Cursor, and Windsurf to the UpvotePulse hosted Streamable HTTP MCP server (`com.upvotepulse/mcp`).

- **Endpoint**: `https://upvotepulse.com/mcp`
- **Canonical guide**: <https://upvotepulse.com/mcp/>
- **Server card**: <https://upvotepulse.com/.well-known/mcp/server-card.json>
- **Required scopes**: `mcp:invoke` + `reddit:read` on `UPVOTEPULSE_API_KEY` (plus an active `Signal` or `Desk` Monitor plan for `list_monitor_events`).

## Config Files

| File | Client | Notes |
| --- | --- | --- |
| [`claude-desktop.json`](./claude-desktop.json) | Claude Desktop | Uses `npx -y mcp-remote` to bridge Streamable HTTP with `Authorization` header. |
| [`cursor-mcp.json`](./cursor-mcp.json) | Cursor (`~/.cursor/mcp.json` or `.cursor/mcp.json`) | Native Streamable HTTP reading `${env:UPVOTEPULSE_API_KEY}`. |
| [`windsurf-mcp.json`](./windsurf-mcp.json) | Windsurf (`~/.codeium/windsurf/mcp_config.json`) | Native Streamable HTTP reading `${env:UPVOTEPULSE_API_KEY}`. |

For Claude Code CLI:

```bash
claude mcp add --transport http upvotepulse https://upvotepulse.com/mcp \
  --header "Authorization: Bearer ${UPVOTEPULSE_API_KEY}"
```

## Seven Read-Only Tools

- `get_subreddit_posts` (`GET /v1/reddit/subreddit/posts`)
- `get_post` (`GET /v1/reddit/post`)
- `get_post_comments` (`GET /v1/reddit/post/comments`)
- `search_reddit_posts` (`GET /v1/reddit/search`)
- `get_user_overview` (`GET /v1/reddit/user/overview`)
- `get_user_posts` (`GET /v1/reddit/user/posts`)
- `list_monitor_events` (`GET /v1/reddit/monitors/events`)

## Verify Discovery (`curl`)

`initialize` and `tools/list` work without an API key:

```bash
curl -sS -X POST https://upvotepulse.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

## Non-Affiliation

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.
