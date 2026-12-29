#!/usr/bin/env python3
"""Minimal HMAC-SHA256 webhook receiver for UpvotePulse Managed Monitors.

Canonical guide: https://upvotepulse.com/guides/reddit-rss-to-slack-discord-webhook/
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import sys
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen

TOLERANCE_SECONDS = 300
MAX_SEEN_EVENTS = 10_000


def verify_webhook_signature(
    secret: str,
    raw_body: bytes,
    timestamp_header: str | None,
    signature_header: str | None,
    now_seconds: int | None = None,
) -> bool:
    if not secret or not timestamp_header or not signature_header:
        return False

    try:
        ts = int(timestamp_header.strip())
    except ValueError:
        return False

    current = int(time.time()) if now_seconds is None else now_seconds
    if abs(current - ts) > TOLERANCE_SECONDS:
        return False

    parts: dict[str, str] = {}
    for segment in signature_header.split(","):
        if "=" not in segment:
            continue
        key, value = segment.split("=", 1)
        parts[key.strip()] = value.strip()

    if parts.get("t") != str(ts) or not parts.get("v1"):
        return False

    signed_payload = f"{ts}.".encode("utf-8") + raw_body
    expected = hmac.new(
        secret.encode("utf-8"), signed_payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(parts["v1"].lower(), expected)


def format_alert_text(event: dict) -> str:
    subreddit = event["subreddit"]
    title = event["title"]
    permalink = event["permalink"]
    full_url = (
        permalink
        if permalink.startswith("http")
        else f"https://www.reddit.com{permalink}"
    )
    return f"r/{subreddit}: {title}\n{full_url}"


def forward_to_chat(event: dict) -> None:
    text = format_alert_text(event)
    slack_url = os.environ.get("SLACK_WEBHOOK_URL")
    discord_url = os.environ.get("DISCORD_WEBHOOK_URL")

    if slack_url:
        req = Request(
            slack_url,
            data=json.dumps({"text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=10):
            pass

    if discord_url:
        req = Request(
            discord_url,
            data=json.dumps({"content": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=10):
            pass


def make_handler(secret: str) -> type[BaseHTTPRequestHandler]:
    seen_order: deque[str] = deque()
    seen_set: set[str] = set()

    class WebhookHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, body: dict) -> None:
            data = json.dumps(body).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)

            timestamp_header = self.headers.get("X-UpvotePulse-Timestamp")
            signature_header = self.headers.get("X-UpvotePulse-Signature")
            event_id = self.headers.get("X-UpvotePulse-Event-Id")
            delivery_id = self.headers.get("X-UpvotePulse-Delivery-Id")

            if not verify_webhook_signature(
                secret=secret,
                raw_body=raw_body,
                timestamp_header=timestamp_header,
                signature_header=signature_header,
            ):
                self._send_json(401, {"error": "invalid_signature"})
                return

            if event_id and event_id in seen_set:
                self._send_json(200, {"ok": True, "duplicate": True, "event_id": event_id})
                return

            event = json.loads(raw_body.decode("utf-8"))
            forward_to_chat(event)

            if event_id:
                if len(seen_order) >= MAX_SEEN_EVENTS:
                    seen_set.discard(seen_order.popleft())
                seen_order.append(event_id)
                seen_set.add(event_id)

            print(
                json.dumps(
                    {
                        "event_id": event_id,
                        "delivery_id": delivery_id,
                        "subreddit": event["subreddit"],
                        "title": event["title"],
                    }
                ),
                flush=True,
            )
            self._send_json(200, {"ok": True, "event_id": event_id})

    return WebhookHandler


def main() -> int:
    secret = os.environ.get("UPVOTEPULSE_WEBHOOK_SECRET")
    if not secret:
        print("UPVOTEPULSE_WEBHOOK_SECRET is required", file=sys.stderr)
        return 1
    port = int(os.environ.get("PORT", "8787"))
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(secret))
    print(f"Listening for UpvotePulse webhooks on http://127.0.0.1:{port}", flush=True)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
