#!/usr/bin/env python3
"""Basic image checks: size, format, corruption. Read-only: never moves or deletes files.

Flags: CORRUPT, TOO_SMALL, TINY_FILE, ODD_FORMAT.

Example:
  python3 check_images.py ./images --min-w 1024 --min-h 1024 --out report.csv
"""
import sys, os, csv, argparse
from PIL import Image

EXT = {".png", ".jpg", ".jpeg", ".webp"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--min-w", type=int, default=1024)
    ap.add_argument("--min-h", type=int, default=1024)
    ap.add_argument("--min-kb", type=int, default=50)
    ap.add_argument("--out", default="", help="CSV output (default: stdout)")
    a = ap.parse_args()
    rows = []
    for root, _, files in os.walk(a.dir):
        for fn in sorted(files):
            if os.path.splitext(fn)[1].lower() not in EXT:
                continue
            p = os.path.join(root, fn)
            flags, w, h, fmt = [], 0, 0, ""
            size = os.path.getsize(p)
            try:
                with Image.open(p) as im:
                    w, h, fmt = im.width, im.height, im.format
                with Image.open(p) as im:
                    im.load()
            except Exception:
                flags.append("CORRUPT")
            if w and (w < a.min_w or h < a.min_h):
                flags.append("TOO_SMALL")
            if size < a.min_kb * 1024:
                flags.append("TINY_FILE")
            if fmt and fmt not in ("PNG", "JPEG", "WEBP"):
                flags.append("ODD_FORMAT")
            rows.append([p, w, h, fmt, size, ";".join(flags) or "OK"])
    fp = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w_ = csv.writer(fp)
    w_.writerow(["path", "width", "height", "format", "bytes", "flags"])
    w_.writerows(rows)
    bad = sum(1 for r in rows if r[-1] != "OK")
    print(f"# total={len(rows)} flagged={bad}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
