# 03 — Read-Only PRAW & `.json` Migration Script (`httpx`)

Unregistered Reddit app revocation begins January 12, 2027, followed by the planned March 2027 closure of remaining public Data API routes. This recipe maps read-only PRAW and `.json` polling calls to synchronous UpvotePulse REST endpoints using `httpx`.

Canonical guide: <https://upvotepulse.com/guides/migrate-praw-and-reddit-json-2027/>

## Endpoint Mapping & Tariff (`2026-12-v2`)

| Legacy PRAW / `.json` Call | UpvotePulse REST Endpoint | Delivered-Page Credits |
| --- | --- | --- |
| `reddit.subreddit("saas").new(limit=25)` | `GET /v1/reddit/subreddit/posts?subreddit=saas&sort=new&limit=25` | `250 cr` cold (`1–25`) / `350 cr` (`26–100`), `50%` off warm |
| `reddit.subreddit("all").search("query", sort="new")` | `GET /v1/reddit/search?q=query&sort=new&limit=25` | `300 cr` cold / `150 cr` warm (`limit <= 25`) |
| `submission.comments.list()` | `GET /v1/reddit/post/comments?id=1abc23d&depth=4&limit=25` | `400 cr` cold (`1–25`) / `450 cr` (`26–100`), `50%` off warm |

Base conversion: `$1.00 = 100,000` non-expiring PAYG credits. HTTP `4xx`, `5xx`, cached empties, verified zero-cost empties, and earned `1:20` Fair Empty responses (cap `50/day`) bill `0` credits.

## Response Envelope

Every HTTP 200 REST response returns:

```json
{
  "data": [],
  "meta": {
    "request_id": "req_01j8x7q1a0",
    "cache_status": "miss",
    "credits_charged": 250,
    "next_cursor": "t3_1h9abc2",
    "item_count": 25,
    "cache_age_seconds": 0,
    "observed_at": "2026-12-29T12:00:00Z"
  }
}
```

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export UPVOTEPULSE_API_KEY="up_your_key_here"
python3 migrate_readonly.py --subreddit saas --query "reddit rss" --limit 10
```

For typed clients and async support, see [`upvotepulse-python`](https://github.com/upvotepulse/upvotepulse-python), [`upvotepulse-js`](https://github.com/upvotepulse/upvotepulse-js), and [`upvotepulse-go`](https://github.com/upvotepulse/upvotepulse-go).

## Non-Affiliation

UpvotePulse is an independent read-only data service unaffiliated with Reddit, Inc.
