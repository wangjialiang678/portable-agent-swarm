"""Deterministic boundary coverage for per-round review metrics."""

import sys
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "portable-swarm" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import swarm_review  # noqa: E402


class ReviewMetricsTest(unittest.TestCase):
    def test_member_durations_merge_repeated_states_and_include_finish_boundary(self):
        review = swarm_review.build_review(
            round_row={
                "run_id": "run-boundaries",
                "key": "boundary",
                "title": "Boundary sample",
                "started_at_ms": 100,
                "finished_at_ms": 200,
                "outcome": "interrupted",
            },
            events=[
                {"id": 1, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"active"}', "created_at_ms": 100},
                {"id": 2, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"waiting"}', "created_at_ms": 130},
                # Repeating the same state must not reset the waiting interval.
                {"id": 3, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"waiting"}', "created_at_ms": 150},
                {"id": 4, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"blocked"}', "created_at_ms": 150},
                {"id": 5, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"completed"}', "created_at_ms": 200},
                {"id": 6, "sender": "coordinator", "to": "@alice", "kind": "handoff",
                 "text": "at finish boundary", "created_at_ms": 199,
                 "acknowledged_at_ms": 200, "acknowledged_by": "alice"},
                # A matching confirmation after finish is recorded but outside this review window.
                {"id": 7, "sender": "coordinator", "to": "bob", "kind": "handoff",
                 "text": "after finish", "created_at_ms": 199,
                 "acknowledged_at_ms": 201, "acknowledged_by": "@bob"},
                # Matching recipient does not make a negative latency measurable.
                {"id": 8, "sender": "coordinator", "to": "alice", "kind": "handoff",
                 "text": "ack before send", "created_at_ms": 200,
                 "acknowledged_at_ms": 199, "acknowledged_by": "@alice"},
                # A ready event is not a handoff, even when it has acknowledgement metadata.
                {"id": 9, "sender": "coordinator", "to": "@alice", "kind": "ready",
                 "text": "ready is evidence, not an assignment", "created_at_ms": 150,
                 "acknowledged_at_ms": 160, "acknowledged_by": "alice"},
            ],
        )

        self.assertEqual(review["wall_clock_ms"], 100)
        self.assertEqual(review["members"]["peak_active"], 1)
        self.assertEqual(review["members"]["waiting_ms"], 20)
        self.assertEqual(review["members"]["blocked_ms"], 50)
        self.assertEqual(review["members"]["final_states"], {"alice": "completed"})
        self.assertEqual(review["handoffs"]["sent"], 3)
        self.assertEqual(review["handoffs"]["acknowledged"], 3)
        self.assertEqual(review["handoffs"]["unacknowledged"], 0)
        self.assertEqual(review["handoffs"]["latencies_ms"], [1])
        self.assertEqual(review["handoffs"]["median_ack_ms"], 1)
        omissions = {item["code"]: item["count"] for item in review["omissions"]}
        self.assertEqual(omissions["incomplete_handoff_timing"], 2)
        self.assertEqual(review["evidence"]["event_count"], 9)
        self.assertEqual(review["evidence"]["timed_event_count"], 9)

    def test_peak_active_follows_event_id_order_and_waiting_is_cut_off_at_now(self):
        review = swarm_review.build_review(
            round_row={
                "run_id": "run-open",
                "key": "open",
                "title": "Open sample",
                "started_at_ms": 1_000,
                "finished_at_ms": None,
                "outcome": None,
            },
            events=[
                {"id": 1, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"active"}', "created_at_ms": 1_000},
                {"id": 2, "sender": "bob", "to": "@all", "kind": "member",
                 "text": '{"name":"bob","state":"active"}', "created_at_ms": 1_500},
                {"id": 3, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"waiting"}', "created_at_ms": 2_000},
            ],
            now=2_500,
        )

        self.assertEqual(review["wall_clock_ms"], 1_500)
        self.assertEqual(review["members"]["peak_active"], 2)
        self.assertEqual(review["members"]["waiting_ms"], 500)
        self.assertEqual(review["members"]["final_states"], {"alice": "waiting", "bob": "active"})
        self.assertIsNone(review["finished_at_ms"])
        self.assertEqual(review["recommendations"], [])

    def test_missing_timestamps_remain_unknown_instead_of_becoming_zero(self):
        review = swarm_review.build_review(
            round_row={
                "run_id": "run-missing-time",
                "key": "missing-time",
                "title": "Missing time sample",
                "started_at_ms": 100,
                "finished_at_ms": 200,
                "outcome": "failed",
            },
            events=[
                {"id": 1, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"active"}', "created_at_ms": 100},
                {"id": 2, "sender": "alice", "to": "@all", "kind": "member",
                 "text": '{"name":"alice","state":"blocked"}', "created_at_ms": None},
            ],
        )

        self.assertIsNone(review["members"]["blocked_ms"])
        self.assertEqual(review["evidence"]["timed_event_count"], 1)
        omissions = {item["code"]: item["count"] for item in review["omissions"]}
        self.assertEqual(omissions["missing_member_timestamps"], 1)
        self.assertEqual(omissions["incomplete_member_intervals"], 1)

    def test_delay_advice_uses_inclusive_duration_and_fraction_cutoffs(self):
        def make_review(finish, transitions):
            return swarm_review.build_review(
                round_row={
                    "run_id": "run-cutoff",
                    "key": "cutoff",
                    "title": "Cutoff sample",
                    "started_at_ms": 0,
                    "finished_at_ms": finish,
                    "outcome": "completed",
                },
                events=[
                    {"id": index, "sender": name, "to": "@all", "kind": "member",
                     "text": '{"name":"%s","state":"%s"}' % (name, state),
                     "created_at_ms": timestamp}
                    for index, (name, state, timestamp) in enumerate(transitions, start=1)
                ],
            )

        below_duration = make_review(200_000, [
            ("alice", "active", 0),
            ("alice", "waiting", 0),
            ("alice", "completed", 59_999),
        ])
        self.assertEqual(below_duration["members"]["longest_wait"]["duration_ms"], 59_999)
        self.assertEqual(below_duration["recommendations"], [])

        at_cutoff = make_review(300_000, [
            ("alice", "blocked", 0),
            ("bob", "blocked", 30_000),
            ("charlie", "waiting", 100_000),
            ("alice", "completed", 60_000),
            ("bob", "completed", 90_000),
            ("charlie", "completed", 160_000),
        ])
        self.assertEqual(at_cutoff["members"]["blocked_ms"], 120_000)
        self.assertEqual(at_cutoff["members"]["blocked_wall_clock_ms"], 90_000)
        self.assertEqual(at_cutoff["members"]["blocked_wall_clock_fraction"], 0.3)
        self.assertEqual(at_cutoff["members"]["longest_block"]["duration_ms"], 60_000)
        self.assertEqual(at_cutoff["members"]["longest_wait"]["duration_ms"], 60_000)
        self.assertEqual(len(at_cutoff["recommendations"]), 2)


if __name__ == "__main__":
    unittest.main()
