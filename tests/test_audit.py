"""Regression and counterexample tests for the pinned policy and the two controls."""
from pathlib import Path
import unittest

from gate import audit, history, independent
from geometry.verify import run_case
from textual.verify import score, scan

ROOT = Path(__file__).resolve().parents[1]


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table, cls.phase = audit.read_policy()

    def test_epoch_and_disjointness(self):
        self.assertEqual(set(self.phase), set(range(200)))
        self.assertEqual([list(self.phase.values()).count(k) for k in range(8)], [25]*8)

    def test_cross_phase_collision_is_detected(self):
        raw = bytearray((ROOT / "gate" / "policy_v2_3_1920b.lut").read_bytes())
        raw[4] = raw[0]
        with self.assertRaisesRegex(ValueError, "overlap"):
            independent.decode(raw)

    def test_same_bag_different_verdict(self):
        self.assertEqual(audit.replay(self.table, 0, [50, 56]), 18)
        self.assertIsNone(audit.replay(self.table, 0, [56, 50]))
        with self.assertRaises(ValueError):
            history.encode(self.table, 0, [56, 50])

    def test_two_destinations(self):
        seqs = [(50, 56, 68, 88), (50, 44, 71, 97)]
        self.assertEqual([sum(s) for s in seqs], [262,262])
        self.assertEqual([audit.replay(self.table, 0, s) for s in seqs], [37,35])

    def test_four_destinations(self):
        matches = {dest for _, ops, dest in audit.paths(self.table,1,1)
                   if len(ops)==8 and sum(ops)==785}
        self.assertEqual(matches, {17,19,21,23})

    def test_all_byte_values(self):
        for value in range(256):
            record = bytes([value])
            ops, dest = history.decode(self.table, 24, 8, record)
            self.assertEqual(history.encode(self.table, 24, ops), record)
            self.assertEqual(audit.replay(self.table, 24, ops), dest)

    def test_known_history_and_convention(self):
        ops = (23,44,71,88,108,133,156,198)
        self.assertEqual(history.decode(self.table,24,8,b"\x0f"),(ops,44))
        self.assertEqual(sum(ops),821)
        self.assertEqual(history.encode(self.table,24,ops).hex(),"0f")

    def test_same_outcome_distinct_paths(self):
        group = [(o,d) for _,o,d in audit.paths(self.table,24,24)
                 if len(o)==8 and sum(o)==821]
        self.assertEqual(sum(d==44 for _,d in group),21)
        self.assertEqual(sum(d==42 for _,d in group),1)
        self.assertEqual(len({history.encode(self.table,24,o) for o,d in group}),22)

    def test_byte_has_no_tamper_detection(self):
        # Changing one bit of an eight-step history yields another valid path.
        p = history.decode(self.table,24,8,b"\x0f")[0]
        q = history.decode(self.table,24,8,b"\x0e")[0]
        self.assertNotEqual(p,q)
        self.assertIsNotNone(audit.replay(self.table,24,q))

    def test_malformed_frames(self):
        for case in [(0,1,b"\x00"),(48,8,b"\x00"),(-1,2,b"\x00"),(0,9,b"\x00"),
                     (1,2,b"\x04"),(1,2,b""),(1,2,b"\x00\x00")]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                history.decode(self.table,*case)


class CompanionTests(unittest.TestCase):
    def test_smallest_gap(self):
        case = run_case(5)
        self.assertEqual(case["missing"],3)
        self.assertEqual(case["repairs"],[[4,2],[4,3]])

    def test_iota_and_final_sigma(self):
        self.assertEqual(score("αὐτῷ")[:2], (1511,1501))
        self.assertEqual(score("ς"),score("σ"))
        self.assertEqual(score("ἀγάπη")[:2],(93,93))

    def test_proper_prefix_excludes_whole_verse(self):
        rows = [{"bcv":"010101","book":"Mt","counted":"2701"},
                {"bcv":"010102","book":"Mt","counted":"6328"}]
        self.assertEqual(scan(rows,"counted")["joint_chapters"],[])
        rows[0]["counted"] += " 1"
        self.assertEqual(scan(rows,"counted")["joint_chapters"],["Mt 1"])


if __name__ == "__main__":
    unittest.main()
