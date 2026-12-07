#!/usr/bin/env python3
"""List models and saved workflows known to ComfyUI (read-only GET).

Prints counts per folder. Folders that do not exist on this ComfyUI build
are reported as unavailable instead of failing the whole run.

Examples:
  python3 comfy_inventory.py
  python3 comfy_inventory.py --out ./inventory_out
"""
import sys, json, os, argparse
from _common import get_json, resolve_url

FOLDERS = ["checkpoints", "diffusion_models", "unet", "loras", "vae", "text_encoders",
           "clip", "upscale_models", "controlnet", "embeddings"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="ComfyUI base URL (default: $COMFY_URL or http://your-comfy-host:8188)")
    ap.add_argument("--out", default="", help="directory to save inventory.json (names only, no file contents)")
    a = ap.parse_args()
    base = resolve_url(a.url)
    inv = {}
    for f in FOLDERS:
        try:
            inv[f] = get_json(base, f"/models/{f}")
        except Exception:
            inv[f] = "unavailable"
    try:
        inv["workflows"] = get_json(base, "/userdata?dir=workflows&recurse=true&split=false&full_info=false")
    except Exception:
        inv["workflows"] = "unavailable"
    for k, v in inv.items():
        print(f"{k}: {len(v) if isinstance(v, list) else v}")
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        path = os.path.join(a.out, "inventory.json")
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(inv, fp, indent=1)
        print("saved", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
