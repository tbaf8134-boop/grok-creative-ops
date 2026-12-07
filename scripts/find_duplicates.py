#!/usr/bin/env python3
"""Find duplicate images. Read-only: reports pairs only, never moves or deletes files.

  exact = identical SHA-256
  near  = average-hash and difference-hash Hamming distance both <= --dist (64-bit each)

Example:
  python3 find_duplicates.py ./images --dist 5 --out dup.csv
"""
import sys, os, csv, argparse, hashlib, itertools, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from PIL import Image

EXT = {".png", ".jpg", ".jpeg", ".webp"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def hashes(p):
    with Image.open(p) as im:
        g = im.convert("L")
        px = list(g.resize((8, 8), Image.LANCZOS).getdata())
        m = sum(px) / 64
        ah = sum(1 << i for i, v in enumerate(px) if v > m)
        dp = list(g.resize((9, 8), Image.LANCZOS).getdata())
        dh, i = 0, 0
        for r in range(8):
            for c in range(8):
                if dp[r * 9 + c] > dp[r * 9 + c + 1]:
                    dh |= 1 << i
                i += 1
    return ah, dh


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--dist", type=int, default=5, help="max Hamming distance for 'near' (default 5)")
    ap.add_argument("--out", default="", help="CSV output (default: stdout)")
    a = ap.parse_args()
    items = []
    for root, _, files in os.walk(a.dir):
        for fn in sorted(files):
            if os.path.splitext(fn)[1].lower() in EXT:
                p = os.path.join(root, fn)
                try:
                    items.append((p, sha(p), *hashes(p)))
                except Exception as e:
                    print("skip", p, e, file=sys.stderr)
    rows, seen = [], {}
    for p, s, *_ in items:
        if s in seen:
            rows.append(["exact", seen[s], p, 0])
        else:
            seen[s] = p
    for (p1, s1, a1, d1), (p2, s2, a2, d2) in itertools.combinations(items, 2):
        if s1 == s2:
            continue
        dist = max(bin(a1 ^ a2).count("1"), bin(d1 ^ d2).count("1"))
        if dist <= a.dist:
            rows.append(["near", p1, p2, dist])
    fp = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.writer(fp)
    w.writerow(["type", "file_a", "file_b", "distance"])
    w.writerows(rows)
    print(f"# files={len(items)} pairs={len(rows)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
