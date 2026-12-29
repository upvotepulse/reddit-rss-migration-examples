#!/usr/bin/env python3
"""Read-only migration example replacing PRAW / .json polling with UpvotePulse REST.

OpenAPI 3.1 contract: https://upvotepulse.com/openapi.json
Canonical guide: https://upvotepulse.com/guides/migrate-praw-and-reddit-json-2027/
"""

from __future__ import annotations

import argparse
import os
import sys

import httpx

BASE_URL = "https://upvotepulse.com"


def get_envelope(client: httpx.Client, path: str, params: dict) -> dict:
    response = client.get(path, params=params)
    if response.status_code == 401:
        raise SystemExit("HTTP 401: Check UPVOTEPULSE_API_KEY (0 credits billed).")
    if response.status_code == 402:
        payload = response.json()
        code = payload.get("error", {}).get("code", payload.get("code", "payment_required"))
        raise SystemExit(f"HTTP 402 ({code}): Top up credits or verify API key (0 credits billed).")
    if response.status_code == 429:
        retry = response.headers.get("Retry-After", "60")
        raise SystemExit(f"HTTP 429: Rate limited. Retry after {retry}s (0 credits billed).")
    response.raise_for_status()
    return response.json()


def print_meta(label: str, meta: dict) -> None:
    print(
        f"[{label}] request_id={meta['request_id']} "
        f"cache_status={meta['cache_status']} "
        f"credits_charged={meta['credits_charged']} "
        f"next_cursor={meta['next_cursor']}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Fetch public subreddit posts, search hits, and comments via UpvotePulse."
    )
    parser.add_argument("--subreddit", default="saas")
    parser.add_argument("--query", default="reddit rss")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--post-id", default=None, help="Optional base36 post ID for comments.")
    args = parser.parse_args()

    api_key = os.environ.get("UPVOTEPULSE_API_KEY")
    if not api_key:
        print("UPVOTEPULSE_API_KEY is required", file=sys.stderr)
        return 1

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "application/json",
    }

    with httpx.Client(base_url=BASE_URL, headers=headers, timeout=30.0) as client:
        # Replaces: reddit.subreddit(subreddit).new(limit=limit)
        posts_env = get_envelope(
            client,
            "/v1/reddit/subreddit/posts",
            {"subreddit": args.subreddit, "sort": "new", "limit": args.limit},
        )
        print_meta("subreddit/posts", posts_env["meta"])
        for post in posts_env["data"]:
            print(f"  - {post['id']} (score={post['score']}, comments={post['num_comments']}): {post['title']}")

        # Replaces: reddit.subreddit("all").search(query, sort="new", limit=limit)
        search_limit = min(max(args.limit, 1), 25)
        search_env = get_envelope(
            client,
            "/v1/reddit/search",
            {"q": args.query, "sort": "new", "time": "week", "limit": search_limit},
        )
        print_meta("search", search_env["meta"])
        for post in search_env["data"]:
            print(f"  - r/{post['subreddit']} {post['id']}: {post['title']}")

        target_post_id = args.post_id
        if target_post_id is None and posts_env["data"]:
            target_post_id = posts_env["data"][0]["id"]

        if target_post_id:
            # Replaces: reddit.submission(id=target_post_id).comments.list()
            comments_env = get_envelope(
                client,
                "/v1/reddit/post/comments",
                {"id": target_post_id, "sort": "top", "depth": 3, "limit": args.limit},
            )
            print_meta("post/comments", comments_env["meta"])
            for comment in comments_env["data"]:
                preview = comment["body"].replace("\n", " ")[:100]
                print(f"  - depth={comment['depth']} id={comment['id']}: {preview}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
