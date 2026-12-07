#!/usr/bin/env python3
"""Check whether ComfyUI is reachable and summarize its state (read-only GET).

Examples:
  python3 comfy_status.py
  python3 comfy_status.py --url http://your-comfy-host:8188 --json
"""
import sys, json, argparse
from _common import get_json, resolve_url


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", help="ComfyUI base URL (default: $COMFY_URL or http://your-comfy-host:8188)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of one line")
    a = ap.parse_args()
    base = resolve_url(a.url)
    try:
        s = get_json(base, "/system_stats")
        q = get_json(base, "/queue")
    except Exception as e:
        print(f"UNREACHABLE {base}: {e}")
        return 2
    sysi = s.get("system", {})
    dev = (s.get("devices") or [{}])[0]
    out = {
        "url": base,
        "comfyui": sysi.get("comfyui_version"),
        "os": sysi.get("os"),
        "ram_free_gb": round(sysi.get("ram_free", 0) / 2**30, 1),
        "gpu": dev.get("name"),
        "vram_total_gb": round(dev.get("vram_total", 0) / 2**30, 1),
        "vram_free_gb": round(dev.get("vram_free", 0) / 2**30, 1),
        "queue_running": len(q.get("queue_running", [])),
        "queue_pending": len(q.get("queue_pending", [])),
    }
    print(json.dumps(out, indent=2) if a.json else " | ".join(f"{k}={v}" for k, v in out.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
