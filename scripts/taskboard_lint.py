#!/usr/bin/env python3
"""Validate a TaskBoard index.csv.

Checks: column set, unknown status, duplicate Task_ID, IN_PROGRESS without
Assigned_Agent/Claimed_At, Approval_Required=Yes while READY/IN_PROGRESS,
Retry_Count >= 2 without FAILED/BLOCKED/DONE.

Exit code 0 = no problems, 1 = problems found.

Example:
  python3 taskboard_lint.py templates/TaskBoard/index.csv
"""
import sys, csv, argparse

COLS = ["Task_ID", "Business_ID", "Assigned_Agent", "Objective", "Input", "Required_Output",
        "Acceptance_Criteria", "Priority", "Status", "Resource_Budget", "Retry_Count",
        "Approval_Required", "Result_File", "Claimed_At"]
STATUSES = {"BACKLOG", "READY", "IN_PROGRESS", "REVIEW", "APPROVAL_REQUIRED", "DONE", "BLOCKED", "FAILED"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    a = ap.parse_args()
    probs, ids, n = [], set(), 0
    with open(a.csv, encoding="utf-8", newline="") as fp:
        rd = csv.DictReader(fp)
        if rd.fieldnames != COLS:
            probs.append(f"columns mismatch: {rd.fieldnames}")
        for r in rd:
            n += 1
            t = r.get("Task_ID") or "?"
            if t in ids:
                probs.append(f"{t}: duplicate id")
            ids.add(t)
            st = r.get("Status")
            if st not in STATUSES:
                probs.append(f"{t}: bad status {st}")
            if st == "IN_PROGRESS" and not (r.get("Assigned_Agent") and r.get("Claimed_At")):
                probs.append(f"{t}: IN_PROGRESS without Assigned_Agent/Claimed_At")
            if (r.get("Approval_Required") or "").upper().startswith("YES") and st in ("READY", "IN_PROGRESS"):
                probs.append(f"{t}: needs approval but {st}")
            try:
                if int(r.get("Retry_Count") or 0) >= 2 and st not in ("FAILED", "BLOCKED", "DONE"):
                    probs.append(f"{t}: retry>=2 -> should be FAILED/BLOCKED")
            except ValueError:
                probs.append(f"{t}: Retry_Count not an integer")
    print(f"tasks={n} problems={len(probs)}")
    for p in probs:
        print(" -", p)
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
