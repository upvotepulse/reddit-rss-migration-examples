# 05 — n8n Monitoring Workflow (HMAC Webhook + Streamable HTTP MCP)

Importable n8n workflow JSON combining two UpvotePulse monitoring patterns:

1. **Signed Webhook Trigger** (`n8n-nodes-base.webhook` with `rawBody: true`) -> **HMAC-SHA256 Verifier** (`n8n-nodes-base.code`) validating `X-UpvotePulse-Timestamp` and `X-UpvotePulse-Signature` -> **Format Alert** output ready for Slack, Discord, or Notion nodes.
2. **Streamable HTTP MCP Client Tool** (`@n8n/n8n-nodes-langchain.mcpClientTool`) pointing to `https://upvotepulse.com/mcp` (`serverTransport: "httpStreamable"`, `authentication: "bearerAuth"`) so an n8n AI Agent node can call `get_post_comments` and the other six read-only tools on demand.

Canonical guide: <https://upvotepulse.com/guides/n8n-reddit-monitoring-mcp-webhook/>

## Setup After Importing `workflow-mcp-and-webhook.json`

1. In n8n, open **Workflows -> Import from File** and select [`workflow-mcp-and-webhook.json`](./workflow-mcp-and-webhook.json).
2. Set `UPVOTEPULSE_WEBHOOK_SECRET` in your n8n runtime environment (and allow built-in `crypto` in Code nodes on self-hosted n8n via `NODE_FUNCTION_ALLOW_BUILTIN=crypto`).
3. Create an n8n **Bearer Auth** credential containing your `UPVOTEPULSE_API_KEY` (`up_...` prefix, scopes `mcp:invoke` + `reddit:read`) and attach it to the **UpvotePulse MCP Client Tool** node.
4. Connect the **UpvotePulse MCP Client Tool** node to your AI Agent node's `ai_tool` input, and connect **Verify HMAC Signature** to your Slack or Discord node.
5. Copy the Webhook Trigger production URL into your `Signal` or `Desk` UpvotePulse Monitor rule.

For scheduled polling templates using the community node (`usableAsTool: true`), see [`upvotepulse/n8n-nodes-upvotepulse`](https://github.com/upvotepulse/n8n-nodes-upvotepulse).

## Non-Affiliation

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.
