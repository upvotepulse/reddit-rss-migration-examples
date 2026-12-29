# Reddit RSS & Data API Migration Examples (`upvotepulse`)

Minimal, runnable migration recipes for teams moving off retired public Reddit `.rss` feeds (retired November 13, 2026) and read-only PRAW or `.json` polling scripts ahead of the March 2027 public Data API cutoff.

Built against the live [UpvotePulse](https://upvotepulse.com/) [OpenAPI 3.1 contract](https://upvotepulse.com/openapi.json) and [RSS & `.json` Migration Checker](https://upvotepulse.com/tools/rss-migration-checker/).

## Recipes

| Folder | Workflow | Canonical Guide |
| --- | --- | --- |
| [`01-private-atom-feed/`](./01-private-atom-feed/) | Subscribe to private RFC 4287 Atom 1.0 URLs in NetNewsWire, Inoreader, FreshRSS, Feedbin, or Miniflux, plus a zero-dependency OPML 2.0 generator (`generate_opml.py`). | [Private Atom 1.0 Guide](https://upvotepulse.com/guides/reddit-rss-to-private-atom/) |
| [`02-webhook-hmac-receiver/`](./02-webhook-hmac-receiver/) | Zero-dependency Node.js (`server.mjs`) and Python (`receiver.py`) receivers verifying `X-UpvotePulse-Timestamp` and `X-UpvotePulse-Signature` (HMAC-SHA256) with optional Slack and Discord forwarding. | [Slack, Discord & Webhook Guide](https://upvotepulse.com/guides/reddit-rss-to-slack-discord-webhook/) |
| [`03-praw-and-json-migration/`](./03-praw-and-json-migration/) | Python `httpx` script mapping read-only PRAW and `.json` calls to `/v1/reddit/subreddit/posts`, `/v1/reddit/search`, and `/v1/reddit/post/comments` with exact response envelopes. | [Migrate PRAW & `.json` Guide](https://upvotepulse.com/guides/migrate-praw-and-reddit-json-2027/) |
| [`04-mcp-client-configs/`](./04-mcp-client-configs/) | Ready-to-copy Streamable HTTP MCP configs for Claude Desktop, Cursor, and Windsurf targeting `https://upvotepulse.com/mcp`. | [Hosted MCP Setup Guide](https://upvotepulse.com/mcp/) |
| [`05-n8n-monitoring-workflow/`](./05-n8n-monitoring-workflow/) | Importable n8n workflow JSON pairing signed Monitor webhooks with an n8n AI Agent Streamable HTTP MCP Client Tool node. | [n8n Reddit Monitoring Guide](https://upvotepulse.com/guides/n8n-reddit-monitoring-mcp-webhook/) |

## Prerequisites

- **Private Atom feeds**: Active UpvotePulse Managed Monitor plan (`Feed`, `Signal`, or `Desk`) emitting secret-tokenized `/feeds/atom/{token}.xml` URLs.
- **REST API & Hosted MCP**: An `UPVOTEPULSE_API_KEY` (`up_...` prefix) from the [UpvotePulse Console](https://upvotepulse.com/console/keys). A cardless Free Developer tier (`12,500` credits and `50` requests per UTC month) is available for testing.
- **Signed HTTPS webhooks**: Active `Signal` or `Desk` Monitor plan emitting a one-time HMAC-SHA256 signing secret (`UPVOTEPULSE_WEBHOOK_SECRET`).

## Related Resources

- [UpvotePulse Home](https://upvotepulse.com/)
- [RSS & `.json` Migration Checker](https://upvotepulse.com/tools/rss-migration-checker/)
- [REST API Documentation](https://upvotepulse.com/docs/)
- [OpenAPI 3.1 Specification](https://upvotepulse.com/openapi.json)
- [Hosted MCP Server Guide](https://upvotepulse.com/mcp/)
- [Pricing & Monitor Plans](https://upvotepulse.com/pricing/)
- [Official Docs & Specs (`upvotepulse/docs`)](https://github.com/upvotepulse/docs)
- [Official SDKs: Go](https://github.com/upvotepulse/upvotepulse-go) · [Python](https://github.com/upvotepulse/upvotepulse-python) · [TypeScript/JS](https://github.com/upvotepulse/upvotepulse-js) · [MCP](https://github.com/upvotepulse/upvotepulse-mcp) · [n8n Node](https://github.com/upvotepulse/n8n-nodes-upvotepulse)

## Scope & Non-Affiliation

All examples access strictly read-only public Reddit data with zero posting, voting, moderation, or account-automation functionality.

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.

## License

[MIT](./LICENSE)
