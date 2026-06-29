#!/usr/bin/env python3
"""List all homepage images from live site with suggested local paths."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from urllib.parse import urlparse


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


def to_local_path(src: str) -> str:
    if src.startswith("/"):
        return src
    parsed = urlparse(src)
    path = parsed.path
    if "/wp-content/uploads/" in path:
        return path.split("/wp-content/uploads/", 1)[0] + "/wp-content/uploads/" + path.split("/wp-content/uploads/", 1)[1]
    return path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: extract-live-homepage-images.py https://example.nl/")
        raise SystemExit(2)

    base = sys.argv[1].rstrip("/") + "/"
    html = fetch(base)

    # Exclude header/footer images — main content only
    main_match = re.search(r'<main[\s\S]*?</main>', html, re.I)
    scope = main_match.group(0) if main_match else html

    seen: set[str] = set()
    images: list[dict] = []
    for src in re.findall(r'<img[^>]+src="([^"]+)"', scope, re.I):
        if src in seen:
            continue
        seen.add(src)
        local = to_local_path(src)
        if "/wp-content/" in local:
            suggested = local
        else:
            suggested = local
        images.append({"live_src": src, "suggested_local": suggested})

    print(json.dumps({"count": len(images), "images": images}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
