#!/usr/bin/env python3
"""Verify all homepage images in dist/index.html exist in public/."""

from __future__ import annotations

import re
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: verify-homepage-images.py /path/to/astro-project")
        raise SystemExit(2)

    root = Path(sys.argv[1]).resolve()
    dist_index = root / "dist" / "index.html"
    public = root / "public"

    if not dist_index.exists():
        print(f"Missing {dist_index} — run npm run build first")
        raise SystemExit(1)

    html = dist_index.read_text(encoding="utf-8", errors="replace")
    paths = set(
        re.findall(
            r'(?:src|href)="(/[^"?#]+\.(?:jpg|jpeg|png|webp|gif|svg|avif))"',
            html,
            re.I,
        )
    )

    missing: list[str] = []
    for path in sorted(paths):
        local = public / path.lstrip("/")
        if not local.is_file():
            missing.append(path)

    if missing:
        print(f"FAIL: {len(missing)} missing homepage assets:")
        for path in missing:
            print(f"  {path}")
        raise SystemExit(1)

    print(f"PASS: all {len(paths)} homepage image paths exist in public/")


if __name__ == "__main__":
    main()
