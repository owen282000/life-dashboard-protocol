#!/usr/bin/env python3
"""Thins out what a reference receiver's --state prints, to test vectors/check_receiver.py in CI.

    receiver.py --db r.db --state | python3 .github/scripts/thin_state.py --keep records.steps:uuid,count

A receiver may keep less than a payload carries (R4), and the checker compares only the types and
fields the state command prints. This turns a reference receiver into such a receiver: --keep
PART.TYPE keeps one type, with every field, and PART.TYPE:FIELD,FIELD keeps only those fields of
each record, day or bucket. Every other type is left out, and so is hrv unless --hrv is given.

The other options break the state on purpose, for a run that has to fail:

    --drop PART.TYPE      leave out the first record, day or bucket of that type, by its key
    --change PART.TYPE.FIELD   add 1 to that number in the first one of that type
    --nothing             print {"hrv": {}} whatever the receiver holds

Standard library only. Reads the state from stdin and prints the result.
"""

from __future__ import annotations

import argparse
import json
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--keep", action="append", default=[], metavar="PART.TYPE[:FIELD,...]")
    parser.add_argument("--hrv", action="store_true", help="keep the hrv method")
    parser.add_argument("--drop", action="append", default=[], metavar="PART.TYPE")
    parser.add_argument("--change", action="append", default=[], metavar="PART.TYPE.FIELD")
    parser.add_argument("--nothing", action="store_true")
    args = parser.parse_args()
    held = json.load(sys.stdin)
    if args.nothing:
        print(json.dumps({"hrv": {}}))
        return 0

    out: dict = {}
    for rule in args.keep:
        name, _, fields = rule.partition(":")
        part, kind = name.split(".", 1)
        entries = held.get(part, {}).get(kind, {})
        wanted = set(fields.split(",")) if fields else None
        out.setdefault(part, {})[kind] = {key: {field: value for field, value in entry.items()
                                                if wanted is None or field in wanted}
                                          for key, entry in entries.items()}
    if args.hrv:
        out["hrv"] = held.get("hrv", {})
    for rule in args.drop:
        part, kind = rule.split(".", 1)
        entries = out.get(part, {}).get(kind, {})
        if entries:
            del entries[min(entries)]
    for rule in args.change:
        part, kind, field = rule.split(".", 2)
        entries = out.get(part, {}).get(kind, {})
        if entries and isinstance(entries[min(entries)].get(field), (int, float)):
            entries[min(entries)][field] += 1
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
