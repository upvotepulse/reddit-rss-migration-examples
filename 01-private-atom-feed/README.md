# 01 — Private Atom 1.0 Feed Setup & OPML Generator

Public Reddit subreddit, search, and user `.rss` endpoints stopped serving feed readers on November 13, 2026. UpvotePulse Managed Monitor rules emit private RFC 4287 Atom 1.0 URLs formatted as:

```text
https://upvotepulse.com/feeds/atom/<your_secret_token>.xml
```

Treat each token as a bearer credential. Rotate the token in `/console/monitors` if a feed link is shared unintentionally.

Canonical guide: <https://upvotepulse.com/guides/reddit-rss-to-private-atom/>

## Feed Reader Configuration

| RSS Reader | Setup Steps | Notes |
| --- | --- | --- |
| **NetNewsWire** (macOS / iOS) | `File -> New Feed`, paste the private Atom 1.0 URL, pick a folder and refresh interval (`30m+`). | Supports HTTP `ETag` / `Last-Modified` caching cleanly. |
| **Inoreader** | `Add Subscription`, paste the private Atom 1.0 URL, assign tags or rules for digests. | Keep the feed inside a private folder to protect the token. |
| **FreshRSS** (Self-hosted) | `Add a feed`, paste the private Atom 1.0 URL, set polling cadence to `30m` or longer. | Compatible with Fever and Google Reader API clients. |
| **Feedbin / Miniflux** | `Subscriptions -> Add Feed`, paste the private Atom 1.0 URL, keep deduplication by Atom ID enabled. | Each entry carries a stable permalink and Atom entry ID. |

## Generate an Importable OPML 2.0 File

Copy [`feeds.example.json`](./feeds.example.json), replace placeholder tokens with your private monitor feed URLs, and run `generate_opml.py` (Python 3.9+ stdlib only):

```bash
cp feeds.example.json feeds.json
# Edit feeds.json with your real /feeds/atom/{token}.xml URLs
python3 generate_opml.py --input feeds.json --output reddit-monitors.opml
```

Keep generated `.opml` files private because each `xmlUrl` embeds a secret feed token.

```bash
# Quick check using the example config without creating a secret file
python3 generate_opml.py --input feeds.example.json --output -
```

## Non-Affiliation

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.
