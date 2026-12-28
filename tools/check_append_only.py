#!/usr/bin/env python3
"""Fail if a push changes or removes any existing line of the ledger files.

Usage: python3 tools/check_append_only.py <old_commit> <new_commit>
Every line must be valid JSON with the fields its file requires; ids must be in order.
"""
import json
import re
import subprocess
import sys

FILES = {
    "forecasts.jsonl": {"forecast": ["id", "created", "question", "probability", "resolves_on",
                                     "resolution_source", "base_rate", "adjustment"],
                        "post": ["id", "post"],
                        "correction": ["id", "corrects", "note"]},
    "resolutions.jsonl": {"resolution": ["id", "resolved", "outcome", "evidence", "resolver"],
                          "correction": ["id", "corrects", "note"]},
}
ZERO = "0" * 40


def lines_at(commit, path):
    if commit == ZERO:
        return []
    r = subprocess.run(["git", "show", "%s:%s" % (commit, path)], capture_output=True, text=True)
    if r.returncode != 0:
        return []
    return r.stdout.splitlines()


def check_line(path, n, line):
    try:
        obj = json.loads(line)
    except json.JSONDecodeError as e:
        sys.exit("%s:%d is not valid JSON: %s" % (path, n, e))
    kind = obj.get("type")
    if kind not in FILES[path]:
        sys.exit("%s:%d has unknown type %r" % (path, n, kind))
    missing = [f for f in FILES[path][kind] if f not in obj]
    if missing:
        sys.exit("%s:%d (%s) lacks fields %s" % (path, n, kind, missing))
    if not re.fullmatch(r"F-\d{4}", str(obj["id"])):
        sys.exit("%s:%d bad id %r" % (path, n, obj["id"]))
    if kind == "forecast":
        p = obj["probability"]
        if not (isinstance(p, (int, float)) and 0.01 <= p <= 0.99):
            sys.exit("%s:%d probability must be 0.01..0.99" % (path, n))
        a = obj["adjustment"]
        if not (isinstance(a, dict) and abs(a.get("points", 99)) <= 15 and "reason" in a):
            sys.exit("%s:%d adjustment must be {points: |x|<=15, reason}" % (path, n))
    if kind == "resolution" and obj["outcome"] not in (0, 1):
        sys.exit("%s:%d outcome must be 0 or 1" % (path, n))
    return obj


def main():
    old, new = sys.argv[1], sys.argv[2]
    for path in FILES:
        before, after = lines_at(old, path), lines_at(new, path)
        if after[:len(before)] != before:
            sys.exit("%s: an existing line was changed or removed (only appending is allowed)" % path)
        ids = []
        for n, line in enumerate(after, 1):
            obj = check_line(path, n, line)
            if path == "forecasts.jsonl" and obj["type"] == "forecast":
                ids.append(int(obj["id"][2:]))
        if ids != list(range(1, len(ids) + 1)):
            sys.exit("%s: forecast ids must run F-0001, F-0002, ... without gaps" % path)
    print("ledger ok: only appended")


if __name__ == "__main__":
    main()
