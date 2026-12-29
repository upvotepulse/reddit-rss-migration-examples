#!/usr/bin/env python3
"""Generate an OPML 2.0 subscription file for private UpvotePulse Atom 1.0 feeds.

Canonical guide: https://upvotepulse.com/guides/reddit-rss-to-private-atom/
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from xml.etree.ElementTree import Element, SubElement, indent, tostring


def validate_feed_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Expected https:// feed URL, got: {url!r}")
    if not parsed.path.startswith("/feeds/atom/") or not parsed.path.endswith(".xml"):
        raise ValueError(
            f"Expected /feeds/atom/<token>.xml path, got: {parsed.path!r}"
        )


def build_opml(config: dict) -> bytes:
    title = str(config["title"]).strip()
    feeds = config["feeds"]
    if not title or not isinstance(feeds, list) or not feeds:
        raise ValueError("Config requires non-empty 'title' and 'feeds' list.")

    opml = Element("opml", {"version": "2.0"})
    head = SubElement(opml, "head")
    SubElement(head, "title").text = title
    SubElement(head, "dateCreated").text = datetime.now(timezone.utc).strftime(
        "%a, %d %b %Y %H:%M:%S GMT"
    )

    body = SubElement(opml, "body")
    folders: dict[str, Element] = {}

    for entry in feeds:
        feed_title = str(entry["title"]).strip()
        xml_url = str(entry["xml_url"]).strip()
        html_url = str(entry.get("html_url", "https://upvotepulse.com/")).strip()
        category = str(entry.get("category", "")).strip()

        validate_feed_url(xml_url)

        parent = body
        if category:
            if category not in folders:
                folders[category] = SubElement(
                    body, "outline", {"text": category, "title": category}
                )
            parent = folders[category]

        SubElement(
            parent,
            "outline",
            {
                "type": "rss",
                "text": feed_title,
                "title": feed_title,
                "xmlUrl": xml_url,
                "htmlUrl": html_url,
            },
        )

    indent(opml, space="  ")
    return tostring(opml, encoding="utf-8", xml_declaration=True) + b"\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert private UpvotePulse Atom 1.0 feed configs to OPML 2.0."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to JSON file matching feeds.example.json.",
    )
    parser.add_argument(
        "--output",
        default="reddit-monitors.opml",
        help="Output OPML path, or '-' to write to stdout.",
    )
    args = parser.parse_args()

    config = json.loads(Path(args.input).read_text(encoding="utf-8"))
    opml_bytes = build_opml(config)

    if args.output == "-":
        sys.stdout.buffer.write(opml_bytes)
    else:
        output_path = Path(args.output)
        output_path.write_bytes(opml_bytes)
        print(f"Wrote {len(config['feeds'])} feed(s) to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
