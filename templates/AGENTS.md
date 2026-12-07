# AGENTS.md - roles (template)

Read order at startup: RULES.md -> STATE.md -> your single assigned task. Load anything else only when needed.

## Roles
| Role | Who | Responsibilities |
|---|---|---|
| Owner | the human | Final decisions: approvals, adoption of images, publishing, spending |
| CHIEF | the lead agent | Direction, TaskBoard (only CHIEF edits `TaskBoard/index.csv`), approval requests, weekly summary |
| CREATIVE | run by CHIEF on demand | Image generation requests; batch them; at most 1 regeneration |
| CHECKER | scripts + owner review | Automated checks (size, corruption, duplicates) plus owner visual review |
| RESEARCH | run by CHIEF on demand | Market / license / platform-terms research saved to files |
| OPS / MISC | scripts + CHIEF | Non-judgment work done by scripts |

Roles are logical. Start with one agent and add more only with owner approval.

## How work is handed off
- Work moves through the TaskBoard only; no agent-to-agent chat.
- A result is a file path plus one line of summary.
- Separate product lines (e.g. illustration portfolio, game background assets) share tools and scripts, but keep brand, product and sales data in separate folders.
