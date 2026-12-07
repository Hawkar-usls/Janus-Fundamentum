import unittest
from sat_core import SATInstance
from flow_search import search, verified, GROUPS


class FlowTests(unittest.TestCase):
    def test_all_groups_valid_witness(self):
        inst = SATInstance.build(2, [(1,), (2,)])
        for group in GROUPS:
            r = search(inst, [0, 0], 40, 42, group)
            self.assertEqual(r.status, "SAT")
            self.assertTrue(verified(inst, r.witness))
            self.assertLessEqual(r.work, 40)

    def test_unsat_is_unknown_and_bounded(self):
        inst = SATInstance.build(1, [(1,), (-1,)])
        for group in GROUPS:
            r = search(inst, [0], 17, 12, group)
            self.assertEqual(r.status, "UNKNOWN")
            self.assertIsNone(r.witness)
            self.assertLessEqual(r.work, 17)

    def test_determinism_and_exploration(self):
        inst = SATInstance.build(1, [(1,), (-1,)])
        a = search(inst, [0], 40, 3)
        self.assertEqual(a, search(inst, [0], 40, 3))
        self.assertEqual({x[0] for x in a.trace[:3]}, {"greedy", "novel", "random"})
        self.assertEqual(a.work, sum(len(x[-1])+1 for x in a.trace))

    def test_stop_and_zero_budget(self):
        inst = SATInstance.build(1, [(1,)])
        self.assertEqual(search(inst, [0], 0, 0).status, "UNKNOWN")
        r = search(inst, [0], 50, 0, cancelled=lambda: True)
        self.assertEqual((r.status, r.work), ("STOPPED", 0))
        calls = iter((False, True))
        r = search(inst, [0], 50, 0, cancelled=lambda: next(calls))
        self.assertEqual((r.status, r.work), ("STOPPED", 1))

    def test_empty_clause(self):
        inst = SATInstance.build(1, [()])
        self.assertEqual(search(inst, [0], 10, 1).status, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
