# Skill: Product Packaging (template)
## Purpose
Turn owner-approved images into a delivery ZIP + readme + license note + listing draft (draft only; no publishing).
## Input
Owner-approved image set, product line, product plan, platform-terms notes.
## Steps
1. Copy approved images only into `packages/<product>/` (originals stay put); use sequential file names.
2. Write a README (contents, count, resolution, usage terms) and license text (terms that need owner approval). Include AI-generation disclosure as the platform requires.
3. `python3 scripts/make_package.py SRC OUT.zip --readme README.txt --license LICENSE.txt`.
4. Draft listing text (title, description, tags, proposed price) in `listing_drafts/`, with price backed by research.
5. Check the license audit: if any model/asset is not cleared for commercial use, stop packaging.
## Output
ZIP in `packages/`, draft in `listing_drafts/`, packaging checklist.
## Quality criteria
All images QC-passed and owner-approved; ZIP extracts and matches the manifest; no unverified claims in listing text.
## On error
Unknown license or suspected terms violation: stop and ask the owner. Never publish, upload or send without approval.
