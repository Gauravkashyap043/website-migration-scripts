#!/usr/bin/env python3
"""Extract footer structure from live WordPress/Elementor site as JSON."""

from __future__ import annotations

import json
import re
import subprocess
import sys


def fetch(url: str) -> str:
    result = subprocess.run(
        ["curl", "-sfL", url],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to fetch {url}")
    return result.stdout


def strip_tags(html: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: extract-live-footer.py https://example.nl/")
        raise SystemExit(2)

    base = sys.argv[1].rstrip("/") + "/"
    html = fetch(base)

    footer_match = re.search(
        r'<footer[\s\S]*?</footer>|class="elementor-location-footer"[\s\S]*?(?=<script|<\/body)',
        html,
        re.I,
    )
    if not footer_match:
        print("Could not find footer in HTML", file=sys.stderr)
        raise SystemExit(1)

    footer_html = footer_match.group(0)

    headings = [
        strip_tags(h)
        for h in re.findall(
            r'<h[1-6][^>]*class="[^"]*elementor-heading[^"]*"[^>]*>([\s\S]*?)</h[1-6]>',
            footer_html,
            re.I,
        )
        if strip_tags(h)
    ]

    links = []
    for href, label in re.findall(
        r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]*?)</a>',
        footer_html,
        re.I,
    ):
        label = strip_tags(label)
        if not label or href.startswith("#"):
            continue
        links.append({"label": label, "href": href})

    images = re.findall(r'<img[^>]+src="([^"]+)"', footer_html, re.I)

    output = {
        "headings": headings,
        "links": links,
        "images": images,
        "link_count": len(links),
        "heading_count": len(headings),
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
