# Skill: Image Quality Check (template)
## Purpose
Screen generated images with automated checks plus thumbnail review. Rejects are quarantined, never deleted. The owner makes the final call.
## Input
Image folder, product line, criteria (minimum resolution, minimum file size).
## Steps
1. `python3 scripts/check_images.py DIR --out report.csv` (corrupt / too small / suspicious size).
2. `python3 scripts/find_duplicates.py DIR` (exact and near duplicates); mark one of each pair as a quarantine candidate.
3. Review only passing candidates on a contact sheet (4-8 thumbnails): anatomy artifacts, garbled text-like marks, watermark-like marks, resemblance to existing characters or real people.
4. Record pass / reject / hold with a reason code in a CSV. Do not read images one by one at full size.
5. Move rejects to `Quality_Control/Review_Quarantine/` (only after the quarantine method is approved; before that, keep a list).
## Output
`Quality_Control/<TaskID>_qc.csv`, pass rate, quarantine list.
## Quality criteria
All automated checks OK and no visual NG. Uncertain items are "hold" for the owner, not "pass".
## On error
Unreadable files are CORRUPT and become quarantine candidates. Never treat an uncertain result as a pass.
