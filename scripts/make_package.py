#!/usr/bin/env python3
"""Build a delivery ZIP with a manifest (relative path, bytes, sha256).

Files under any folder whose name contains 'quarantine' are excluded.
Source files are not modified. Refuses to overwrite an existing ZIP.

Example:
  python3 make_package.py ./approved_images ./package.zip --readme README.txt --license LICENSE.txt
"""
import sys, os, csv, io, zipfile, hashlib, argparse


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--readme")
    ap.add_argument("--license")
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refused: would overwrite {a.out}")
    rows = []
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(a.src):
            dirs[:] = [d for d in dirs if "quarantine" not in d.lower()]
            for fn in sorted(files):
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, a.src)
                with open(p, "rb") as f:
                    h = hashlib.sha256(f.read()).hexdigest()
                z.write(p, rel)
                rows.append([rel, os.path.getsize(p), h])
        for extra in (a.readme, a.license):
            if extra:
                z.write(extra, os.path.basename(extra))
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["path", "bytes", "sha256"])
        w.writerows(rows)
        z.writestr("manifest.csv", buf.getvalue())
    print(f"packaged {len(rows)} files -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
