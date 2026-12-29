# 02 — Webhook HMAC-SHA256 Receiver (Node.js & Python)

Minimal, zero-dependency HTTP webhook receivers verifying UpvotePulse Managed Monitor signatures (`Signal` and `Desk` plans) with optional Slack and Discord forwarding.

Canonical guide: <https://upvotepulse.com/guides/reddit-rss-to-slack-discord-webhook/>

## Outbound Headers

| Header | Format | Purpose |
| --- | --- | --- |
| `X-UpvotePulse-Timestamp` | Unix epoch seconds | Reject deliveries outside a `300`-second window. |
| `X-UpvotePulse-Signature` | `t=<unix_sec>,v1=<hex>` | HMAC-SHA256 digest of `"${timestamp}.${rawBody}"`. |
| `X-UpvotePulse-Event-Id` | `evt_...` | Stable matched-event ID for idempotent deduplication. |
| `X-UpvotePulse-Delivery-Id` | `dlv_...` | Shared across retries and manual replays. |

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `UPVOTEPULSE_WEBHOOK_SECRET` | Yes | One-time HMAC-SHA256 signing secret returned by `POST /v1/reddit/monitors`. |
| `PORT` | No | Listen port (default: `8787`). |
| `SLACK_WEBHOOK_URL` | No | Optional Slack incoming webhook URL (`https://hooks.slack.com/services/...`). |
| `DISCORD_WEBHOOK_URL` | No | Optional Discord webhook URL (`https://discord.com/api/webhooks/...`). |

## Run Locally

Node.js 18+:

```bash
export UPVOTEPULSE_WEBHOOK_SECRET="whsec_replace_me"
node server.mjs
```

Python 3.9+:

```bash
export UPVOTEPULSE_WEBHOOK_SECRET="whsec_replace_me"
python3 receiver.py
```

Official SDKs also bundle verified HMAC helpers: [`upvotepulse-js`](https://github.com/upvotepulse/upvotepulse-js), [`upvotepulse-python`](https://github.com/upvotepulse/upvotepulse-python), and [`upvotepulse-go`](https://github.com/upvotepulse/upvotepulse-go).

## Dead-Letter Replay & Dry-Run Preview

- Test filter rules with `POST /v1/reddit/monitors/preview` before publishing (`10/day` included on Signal and Desk).
- Inspect delivery logs via `GET /v1/reddit/monitors/deliveries`.
- Replay eligible `dead_letter` deliveries atomically via `POST /v1/reddit/monitors/deliveries/{id}/replay` with `{"expected_replay_count": 0}` (matching the current `replay_count`, up to `3` cycles).

## Production Note

Both examples track seen `X-UpvotePulse-Event-Id` values in a bounded in-memory set for clarity. Persist seen event IDs in your database or cache before running multiple instances.

## Non-Affiliation

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.
