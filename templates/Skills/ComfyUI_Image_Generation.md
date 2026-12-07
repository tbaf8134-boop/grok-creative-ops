# Skill: ComfyUI Image Generation (template)
## Purpose
Generate images with a project copy of a workflow, within the approved cap, saved only to the project output prefix.
## Input
Task ID, product line, prompt file, project workflow (API-format JSON), approved cap (images / GPU time).
## Steps
1. `python3 scripts/comfy_status.py` to confirm ComfyUI is reachable and the queue is free (read-only).
2. Confirm separation rules: project copy only, prefix `project_output/<line>/<TaskID>_`.
3. Run `python3 scripts/comfy_generate.py ...` as a dry-run first.
4. After owner approval of the cap, add `--execute --max-images N`.
5. Keep the generation log (time, prompt_id, seed, prefix) in `Logs/`. At most 1 regeneration.
## Output
Images under the project prefix, a generation log, one line for image count and GPU seconds.
## Quality criteria
Meets minimum resolution, not corrupt, no resemblance to existing characters or real people, no forbidden elements. Hand off to Image Quality Check.
## On error
If unreachable, retry the read-only check once, then BLOCKED and report. Stop after 2 consecutive errors. Do not silently swap models.
