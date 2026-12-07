# grok-creative-ops

A low-token, file-based multi-agent operations kit for a solo creator, built around **Grok Bot** and a **local ComfyUI** instance reached over a private **Tailscale** network.

It turns creative production (idea -> research -> generation -> quality check -> packaging -> sales review) into a small, auditable system: plain-text management files, a shared task board, and small Python scripts for everything that does not need judgment. The example product lines are an **illustration portfolio** and **game background assets**.

> Status: showcase / template. Nothing here publishes, lists, posts or deletes anything by itself.

## What's inside

| Path | What it is |
|---|---|
| `scripts/` | Small, dependency-light Python tools (status, inventory, dry-run generation, image checks, duplicate detection, packaging, sales aggregation, task-board lint) |
| `templates/` | Generic management files: `AGENTS.md`, `RULES.md`, `STATE.md`, `DECISIONS.md`, a task board, and reusable skill templates |

## Architecture

```mermaid
flowchart LR
    O[Owner<br/>approvals and final adoption]
    C[CHIEF agent<br/>plans, assigns, reports]
    TB[(TaskBoard<br/>index.csv + task files)]
    F[(Management files<br/>RULES / STATE / DECISIONS)]
    S[Scripts<br/>non-judgment work]
    G[Local ComfyUI<br/>private network, one port]
    Q[Quality Control<br/>checks + quarantine]
    P[Packages and listing drafts]
    A[Sales analytics]

    O -- goals / approvals --> C
    C -- writes --> TB
    C -- reads and updates --> F
    TB -- one task at a time --> S
    S -- read-only status / inventory --> G
    S -- dry-run by default --> G
    G -- images --> Q
    Q -- passed + owner approved --> P
    P --> A
    Q -- rejected --> QR[(Review quarantine<br/>never deleted)]
    C -- summary --> O
```

Roles are logical. A single agent can run CHIEF, CREATIVE, CHECKER and RESEARCH on demand; new agents are added only with owner approval.

## Design principles

1. **File-based memory.** Project state lives in short Markdown files (`RULES.md`, `STATE.md`, `DECISIONS.md`). Agents read only what the current task needs.
2. **Task board instead of agent chatter.** Work is handed off through `TaskBoard/index.csv` and one file per task, not through back-and-forth messages.
3. **Scripts for non-judgment work.** Status checks, size checks, duplicate detection, packaging and aggregation are deterministic scripts; the agent only makes judgments.
4. **Event-driven.** Work starts when a task or owner request arrives. No polling loops and no scheduled routines unless approved.
5. **Stop after 2 identical errors.** Repeated failures are not retried in a loop; the task is marked BLOCKED and reported.
6. **Quarantine, not delete.** Rejected images are moved to a review quarantine. Nothing is deleted automatically.
7. **Human approval gates.** Spending, publishing, posting, external sending, deletion, installs, system changes and generation beyond an approved cap all need owner approval.

## Scripts

Requires Python 3.9+ and Pillow (`pip install -r requirements.txt`).

The ComfyUI base URL is taken from `--url`, then `$COMFY_URL`, then the placeholder `http://your-comfy-host:8188`.

| Script | Network | Purpose |
|---|---|---|
| `comfy_status.py` | read-only GET | Is ComfyUI reachable? Version, GPU, free VRAM, queue length |
| `comfy_inventory.py` | read-only GET | Counts of models and saved workflows |
| `comfy_generate.py` | POST only with `--execute` | Queue generation from an API-format workflow; dry-run by default |
| `check_images.py` | none | Size, format and corruption checks |
| `find_duplicates.py` | none | Exact (SHA-256) and near (perceptual hash) duplicates |
| `make_package.py` | none | Delivery ZIP with a SHA-256 manifest; skips quarantine folders |
| `sales_aggregate.py` | none | Profit by product line, product, month or platform |
| `taskboard_lint.py` | none | Validate the task board (columns, statuses, duplicates, approval gaps) |

### comfy_status.py
```bash
python3 scripts/comfy_status.py --url http://your-comfy-host:8188
python3 scripts/comfy_status.py --json
```

### comfy_inventory.py
```bash
python3 scripts/comfy_inventory.py            # counts only
python3 scripts/comfy_inventory.py --out ./inventory_out   # also saves inventory.json (names only)
```

### comfy_generate.py (dry-run by default)
```bash
python3 scripts/comfy_generate.py workflows/project_copy_api.json \
  --prompt-node 6 --prompt-file prompt.txt \
  --prefix project_output/portfolio/T-0001 --prefix-node 9 --seed-node 3 --count 4
```
Add `--execute --max-images 4` only after the owner has approved the cap. Guards: the prefix must start with the required project prefix (`--required-prefix` or `$REQUIRED_OUTPUT_PREFIX`, default `project_output/`); workflow paths matching `$PROTECTED_WORKFLOW_MARKERS` are refused; execution stops after 2 consecutive errors; nothing is deleted.

### check_images.py
```bash
python3 scripts/check_images.py ./images --min-w 1024 --min-h 1024 --out report.csv
```
Flags: `CORRUPT`, `TOO_SMALL`, `TINY_FILE`, `ODD_FORMAT`. Reports only.

### find_duplicates.py
```bash
python3 scripts/find_duplicates.py ./images --dist 5 --out dup.csv
```

### make_package.py
```bash
python3 scripts/make_package.py ./approved_images ./package.zip --readme README.txt --license LICENSE.txt
```

### sales_aggregate.py
Input columns: `date,business,product,platform,gross,fee,cost,units`.
```bash
python3 scripts/sales_aggregate.py sales.csv --by business
python3 scripts/sales_aggregate.py sales.csv --by month
```
Rows with a missing `gross` are reported as unavailable and left out of the totals.

### taskboard_lint.py
```bash
python3 scripts/taskboard_lint.py templates/TaskBoard/index.csv
```
Exit code 1 means problems were found.

## Templates

- `templates/AGENTS.md` - roles and hand-off rules
- `templates/RULES.md` - never-do list, approval gates, token budget, task-board rules
- `templates/STATE.md` - current state (done / next / waiting for approval)
- `templates/DECISIONS.md` - append-only decision log
- `templates/TaskBoard/index.csv` - task board header plus one example task
- `templates/TaskBoard/tasks/T-0001.md` - example task file
- `templates/Skills/` - reusable skill templates with six sections each (purpose, input, steps, output, quality criteria, on error): Market Research, ComfyUI Image Generation, Image Quality Check, Product Packaging

## Safety notes

- **Least privilege.** Expose only the ComfyUI port (e.g. 8188) on the private network using access-control rules; do not open SSH, file shares or other ports to agents.
- **Read-only by default.** `comfy_status.py` and `comfy_inventory.py` only send GET requests. `comfy_generate.py` sends nothing unless `--execute` is given.
- **No credentials in logs.** Never put passwords, API keys, tokens or personal data in chat, files or logs. Use placeholders such as `your-comfy-host` in shared files.
- **Quarantine, not delete.** Rejected images are set aside for owner review.
- **License checks before selling.** Confirm the commercial-use terms of every model and asset, the platform's rules (including AI-content disclosure), and your own eligibility before listing anything. Use only original work.
- **Human in the loop.** Publishing, posting, spending and deletion always require owner approval.

## License

MIT - see [LICENSE](LICENSE).

---

## 日本語の概要

**grok-creative-ops** は、個人クリエイター向けの、トークンを節約するファイルベースのマルチエージェント運用キットです。Grok Bot と、プライベートな Tailscale ネットワーク越しのローカル ComfyUI を組み合わせて使います。

- 状態管理は短い Markdown ファイル（RULES / STATE / DECISIONS）と共有タスクボードで行い、エージェント同士の雑談をなくします。
- 判断のいらない作業（稼働確認、画像検査、重複検出、ZIP化、売上集計）は小さな Python スクリプトに任せます。
- 生成スクリプトは既定で dry-run です。`--execute` と承認済みの上限がそろったときだけ実行します。
- 不合格画像は削除せず隔離します。同じエラーが2回続いたら停止します。
- 課金、出品、投稿、削除などの操作は、必ずオーナーの承認が必要です。
- 販売前に、モデルのライセンス、販売先の規約、AI開示、就労資格を確認してください。
