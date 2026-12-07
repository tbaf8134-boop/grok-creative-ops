# Skill: Market Research (template)
## Purpose
Summarize demand, price ranges, competitors and platform conditions for a product line, with sources.
## Input
Product line, topic (platform terms / competitor pricing), existing files in `Market_Research/`.
## Steps
1. Check existing research files; do not redo known facts.
2. Use public web only (no logins, purchases or form submissions). One topic = at most one research sub-task.
3. For platforms, tabulate fees, AI-content rules, commercial-use rules and payout conditions.
4. For competitors, record price, item count, format and differentiation for a handful of top results. Do not save images; keep URLs and notes.
5. Add a source URL and check date to each row. Separate facts, inferences and proposals.
## Output
`Market_Research/<line>_<topic>.md` (table + short summary + next proposal); one line in the TaskBoard `Result_File`.
## Quality criteria
Every number has a source URL; outdated sources are marked; legal questions are flagged "needs expert review".
## On error
Write "unavailable" instead of guessing. After 2 identical failures, mark the task BLOCKED.
