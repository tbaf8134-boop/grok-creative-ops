#!/usr/bin/env python3
"""Queue image generation from an API-format ComfyUI workflow. DRY-RUN BY DEFAULT.

Safety guards:
  * Nothing is sent unless --execute is given.
  * --execute also requires --max-images >= --count (the owner-approved cap).
  * The output prefix must start with the required project prefix
    (default "project_output/", override with --required-prefix or $REQUIRED_OUTPUT_PREFIX).
  * Workflow paths containing a protected marker (comma list in $PROTECTED_WORKFLOW_MARKERS)
    are refused, so shared/original workflows are not used by mistake.
  * Stops after 2 consecutive failures (no retry loops).
  * Never deletes or moves files.

Example:
  python3 comfy_generate.py workflows/project_copy_api.json \
      --prompt-node 6 --prompt-file prompt.txt \
      --prefix project_output/portfolio/T-0001 --prefix-node 9 --seed-node 3 --count 4
  # add --execute --max-images 4 only after the owner approved the cap
"""
import sys, json, argparse, random, time, csv, os, urllib.request
from _common import resolve_url


def post_json(base, path, obj, timeout=30):
    req = urllib.request.Request(base + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workflow", help="ComfyUI workflow exported with 'Save (API Format)' (a project copy)")
    ap.add_argument("--url", help="ComfyUI base URL (default: $COMFY_URL or http://your-comfy-host:8188)")
    ap.add_argument("--prompt-node", required=True, help="node id of the positive prompt node")
    ap.add_argument("--prompt-field", default="text", help="input field name of the prompt (default: text)")
    ap.add_argument("--prompt-file", required=True, help="text file with the prompt")
    ap.add_argument("--prefix", required=True, help="output filename prefix, e.g. project_output/portfolio/T-0001")
    ap.add_argument("--required-prefix", default=os.environ.get("REQUIRED_OUTPUT_PREFIX", "project_output/"),
                    help="the prefix must start with this (default: project_output/)")
    ap.add_argument("--prefix-node", default="", help="node id of the SaveImage-like node (optional)")
    ap.add_argument("--seed-node", default="", help="node id with a 'seed' input (optional, random per image)")
    ap.add_argument("--count", type=int, default=1, help="number of images to queue (default: 1)")
    ap.add_argument("--max-images", type=int, default=0, help="owner-approved cap; 0 blocks --execute")
    ap.add_argument("--log", default="generation_log.csv", help="CSV log written only when executing")
    ap.add_argument("--execute", action="store_true", help="actually queue the prompts (default: dry-run)")
    a = ap.parse_args()

    if not a.prefix.startswith(a.required_prefix):
        sys.exit(f"refused: prefix must start with '{a.required_prefix}'")
    markers = [m for m in os.environ.get("PROTECTED_WORKFLOW_MARKERS", "").split(",") if m.strip()]
    if any(m.strip() in a.workflow for m in markers):
        sys.exit("refused: workflow path matches a protected marker")
    if a.count < 1:
        sys.exit("count must be >= 1")
    with open(a.workflow, encoding="utf-8") as fp:
        wf = json.load(fp)
    with open(a.prompt_file, encoding="utf-8") as fp:
        text = fp.read().strip()
    if a.prompt_node not in wf:
        sys.exit("prompt node not in workflow")
    if a.execute and (a.max_images <= 0 or a.count > a.max_images):
        sys.exit("refused: --execute needs --max-images (owner-approved) >= --count")

    base = resolve_url(a.url)
    consecutive_errors = 0
    for i in range(a.count):
        w = json.loads(json.dumps(wf))
        w[a.prompt_node]["inputs"][a.prompt_field] = text
        seed = random.randint(0, 2**31 - 1)
        if a.seed_node and a.seed_node in w:
            w[a.seed_node]["inputs"]["seed"] = seed
        out_prefix = f"{a.prefix}_{i:03d}"
        if a.prefix_node and a.prefix_node in w:
            w[a.prefix_node]["inputs"]["filename_prefix"] = out_prefix
        if not a.execute:
            print(f"[dry-run] #{i} seed={seed} prefix={out_prefix} (nothing sent)")
            continue
        try:
            res = post_json(base, "/prompt", {"prompt": w})
            consecutive_errors = 0
        except Exception as e:
            consecutive_errors += 1
            print(f"ERR #{i}: {e}")
            if consecutive_errors >= 2:
                sys.exit("2 consecutive errors: stop and report")
            continue
        new = not os.path.exists(a.log)
        with open(a.log, "a", newline="", encoding="utf-8") as fp:
            cw = csv.writer(fp)
            if new:
                cw.writerow(["time", "prompt_id", "seed", "prefix", "prompt_file"])
            cw.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), res.get("prompt_id"), seed, out_prefix, a.prompt_file])
        print("queued", res.get("prompt_id"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
