# RULES.md (read first) - template

## Never
- Write credentials (passwords, API keys, tokens, card numbers) in chat, files or logs.
- Delete files. Rejected images go to `Quality_Control/Review_Quarantine/`; the owner decides final adoption.
- Use third-party characters, brands or real people in anything meant for sale. Sell only original work.
- Publish or list anything before model/asset licenses, platform terms and eligibility are confirmed.

## Needs owner approval (each time)
Anything that costs money / publishing or listing / posting to social media / sending files externally /
deleting files / installing software / changing workflows or system settings / writing to the production machine /
creating new agents / creating scheduled routines / generating beyond the approved cap.

## Token budget
- Startup reads: RULES -> STATE -> one task.
- Review images as small thumbnails or contact sheets, not one by one at full size.
- At most 1 regeneration per request.
- Non-judgment work is scripted.
- Event-driven: no polling loops, no scheduled routines unless approved.
- After 2 identical errors, stop and report as BLOCKED.
- If a number cannot be measured, write "unavailable" instead of guessing.
- Separate facts, inferences and proposals.

## Task board
- Only CHIEF edits `TaskBoard/index.csv`; each assignee updates only its own `tasks/T-xxxx.md`.
- Before setting IN_PROGRESS, write `Assigned_Agent` and `Claimed_At` (prevents double-claiming).
- Validate with `python3 scripts/taskboard_lint.py templates/TaskBoard/index.csv`.

## Output separation
- Generation output goes only to the project prefix, e.g. `project_output/<line>/<TaskID>_`.
- Workflows: copy an existing workflow and use the copy; never edit shared originals.
