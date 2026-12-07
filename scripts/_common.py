"""Shared helpers for the ComfyUI client scripts (read-only GET helpers).

The ComfyUI base URL is resolved in this order:
  1. --url CLI argument (where the script exposes one)
  2. COMFY_URL environment variable
  3. placeholder default: http://your-comfy-host:8188
"""
import os, json, urllib.request

DEFAULT_URL = "http://your-comfy-host:8188"


def resolve_url(cli_url=None):
    return (cli_url or os.environ.get("COMFY_URL") or DEFAULT_URL).rstrip("/")


def get_json(base_url, path, timeout=15):
    """GET a JSON endpoint. Read-only: this module never sends POST."""
    with urllib.request.urlopen(base_url + path, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))
