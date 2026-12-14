#!/usr/bin/env python3
"""Tests for how vectors/check_receiver.py compares what a receiver holds with a case's state.

    python3 .github/scripts/test_check_receiver.py

A receiver is held to what its state command prints (R4): a type it prints in no case, or a field
it prints on no record of a type, is not compared. What it does print is compared in full: every
record, day and bucket of a printed type by its key, and every printed field by its value, in every
case. Standard library only.
"""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "vectors"))
from check_receiver import Kept, compare_state  # noqa: E402

CASES = {case["name"]: case for case in json.loads((ROOT / "vectors/payloads.json").read_text(encoding="utf-8"))["cases"]}


def thinned(state: dict, keep: dict[tuple[str, str], set[str] | None]) -> dict:
    """The state as a receiver prints it that keeps these types, each with these fields (None: all)."""
    out: dict = {}
    for (part, kind), fields in keep.items():
        entries = state.get(part, {}).get(kind, {})
        out.setdefault(part, {})[kind] = {key: {f: v for f, v in entry.items() if fields is None or f in fields}
                                          for key, entry in entries.items()}
    return out


def check(name: str, held: dict, also: list[dict] | None = None) -> tuple[list[str], bool]:
    """Compare a case with what is held, with Kept taken over this state and those of other cases."""
    return compare_state(CASES[name], held, Kept([held] + (also or [])))


class FullReceiver(unittest.TestCase):
    def test_the_state_itself_passes(self):
        for name, case in CASES.items():
            held = {**copy.deepcopy(case["state"]), **({"hrv": case["hrv"]} if "hrv" in case else {})}
            self.assertEqual(check(name, held)[0], [], name)

    def test_numbers_may_differ_in_the_last_digits(self):
        held = copy.deepcopy(CASES["android-sync"]["state"])
        record = next(iter(held["records"]["steps"].values()))
        record["count"] = record["count"] * (1 + 1e-12)
        self.assertEqual(check("android-sync", held)[0], [])


class ThinnedReceiver(unittest.TestCase):
    keep = {("records", "steps"): {"uuid", "count", "start_time", "end_time"},
            ("days", "daily_totals"): {"date", "steps"},
            ("buckets", "steps"): {"bucket_start", "total", "sample_count"}}

    def test_fewer_types_and_fields_pass(self):
        for name, case in CASES.items():
            self.assertEqual(check(name, thinned(case["state"], self.keep))[0], [], name)

    def test_a_type_that_is_not_printed_is_not_compared(self):
        held = thinned(CASES["android-sync"]["state"], {("records", "steps"): None})
        found, compared = check("android-sync", held)
        self.assertEqual(found, [])
        self.assertTrue(compared)

    def test_a_missing_record_fails(self):
        held = thinned(CASES["android-sync"]["state"], self.keep)
        uuid = sorted(held["records"]["steps"])[0]
        del held["records"]["steps"][uuid]
        self.assertEqual(check("android-sync", held)[0], [f"state.records.steps.{uuid} is missing"])

    def test_a_type_printed_elsewhere_and_left_out_here_fails(self):
        # Printed in another case, so the receiver keeps steps: holding none of them here is a loss.
        other = thinned(CASES["ios-sync"]["state"], self.keep)
        held = thinned(CASES["android-sync"]["state"], {("days", "daily_totals"): {"date", "steps"}})
        found, _ = check("android-sync", held, [other])
        self.assertTrue(found and all("state.records.steps." in d and d.endswith("is missing") for d in found), found)

    def test_a_record_that_should_be_gone_fails(self):
        # deletion: the heart_rate record is deleted in the payload that carries it (R8).
        case = CASES["deletion"]
        held = thinned(case["state"], {("records", "heart_rate"): None, ("records", "nutrition"): None})
        held["records"]["heart_rate"]["deleted-one"] = {"uuid": "deleted-one", "bpm": 60}
        found, compared = check("deletion", held)
        self.assertEqual(found, ["state.records.heart_rate.deleted-one should not be there"])
        self.assertTrue(compared)

    def test_a_deletion_counts_as_compared_for_the_deleted_type(self):
        held = thinned(CASES["deletion"]["state"], {("records", "heart_rate"): None})
        self.assertEqual(check("deletion", held), ([], True))

    def test_a_wrong_value_fails(self):
        held = thinned(CASES["android-sync"]["state"], self.keep)
        uuid = sorted(held["records"]["steps"])[0]
        held["records"]["steps"][uuid]["count"] += 1
        found, _ = check("android-sync", held)
        self.assertEqual(len(found), 1)
        self.assertIn(f"state.records.steps.{uuid}.count is ", found[0])

    def test_a_field_printed_elsewhere_and_left_out_here_fails(self):
        held = thinned(CASES["android-sync"]["state"], self.keep)
        uuid = sorted(held["records"]["steps"])[0]
        del held["records"]["steps"][uuid]["count"]
        other = thinned(CASES["ios-sync"]["state"], self.keep)
        self.assertEqual(check("android-sync", held, [other])[0], [f"state.records.steps.{uuid}.count is missing"])

    def test_a_null_is_a_field_left_out(self):
        held = thinned(CASES["android-sync"]["state"], self.keep)
        uuid = sorted(held["records"]["steps"])[0]
        held["records"]["steps"][uuid]["note"] = None
        self.assertEqual(check("android-sync", held)[0], [])
        held["records"]["steps"][uuid]["count"] = None
        other = thinned(CASES["ios-sync"]["state"], self.keep)
        self.assertEqual(check("android-sync", held, [other])[0], [f"state.records.steps.{uuid}.count is missing"])

    def test_a_field_the_case_does_not_have_fails(self):
        held = thinned(CASES["android-sync"]["state"], self.keep)
        date = sorted(held["days"]["daily_totals"])[0]
        held["days"]["daily_totals"][date]["floors_climbed_guess"] = 0
        self.assertEqual(check("android-sync", held)[0],
                         [f"state.days.daily_totals.{date}.floors_climbed_guess should not be there"])

    def test_a_lost_stage_fails_and_fewer_stage_fields_pass(self):
        case = CASES["android-sync"]
        held = thinned(case["state"], {("records", "sleep"): None})
        for night in held["records"]["sleep"].values():
            night["stages"] = [{"stage": s["stage"], "start_time": s["start_time"]} for s in night["stages"]]
        self.assertEqual(check("android-sync", held)[0], [])
        uuid = sorted(held["records"]["sleep"])[0]
        held["records"]["sleep"][uuid]["stages"].pop()
        found = check("android-sync", held)[0]
        self.assertEqual(len(found), 1)
        self.assertIn(f"state.records.sleep.{uuid}.stages has ", found[0])

    def test_a_combined_bucket_is_compared_on_its_fields(self):
        case = CASES["buckets-same-payload-twice"]  # R10: applied twice, the totals double
        held = thinned(case["state"], self.keep)
        start = sorted(held["buckets"]["steps"])[0]
        held["buckets"]["steps"][start]["total"] *= 2
        found = check("buckets-same-payload-twice", held)[0]
        self.assertEqual(len(found), 1)
        self.assertIn(f"state.buckets.steps.{start}.total is ", found[0])


class NothingToCompare(unittest.TestCase):
    def test_an_empty_state_compares_nothing(self):
        kept = Kept([{"hrv": {}}])
        self.assertEqual(kept.types, set())
        for name, case in CASES.items():
            self.assertEqual(compare_state(case, {"hrv": {}}, kept), ([], False), name)

    def test_a_type_printed_as_empty_is_kept(self):
        held = {"records": {"steps": {}}}
        self.assertEqual(Kept([held]).types, {("records", "steps")})
        # A test ping: nothing to hold, and the receiver keeps steps, so that is compared.
        self.assertEqual(check("android-test-ping", held), ([], True))

    def test_a_case_without_a_kept_type_is_not_compared(self):
        held = thinned(CASES["android-screen-time"]["state"], {("records", "steps"): None})
        self.assertEqual(check("android-screen-time", held), ([], False))

    def test_something_held_that_no_case_has_still_fails(self):
        held = {"records": {"steps": {"x": {"uuid": "x", "count": 1}}}}
        found, _ = check("android-screen-time", held)
        self.assertEqual(found, ["state.records.steps.x should not be there"])


class HeartRateVariability(unittest.TestCase):
    def test_the_method_of_a_kept_type_is_compared(self):
        case = CASES["another-sender"]
        held = {**thinned(case["state"], {("records", "heart_rate_variability"): None}), "hrv": dict(case["hrv"])}
        self.assertEqual(check("another-sender", held)[0], [])
        key = next(iter(case["hrv"]))
        held["hrv"][key] = "rmssd"
        self.assertEqual(check("another-sender", held)[0], [f'state.hrv.{key} is "rmssd", expected "sdnn"'])

    def test_the_method_of_a_type_not_kept_is_not_compared(self):
        case = CASES["another-sender-hrv-buckets"]
        held = {**thinned(case["state"], {("records", "heart_rate_variability"): None}), "hrv": {}}
        self.assertEqual(check("another-sender-hrv-buckets", held)[0], [])


if __name__ == "__main__":
    unittest.main()
