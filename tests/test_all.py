"""Tests for all five modules, using the instructor's data in data/.

Run from the project folder (no extra packages needed):
    python -m unittest discover tests -v
"""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules import m1_prereq, m2_logic, m3_exam, m4_route, m5_counting


def quiet(func, *args, **kwargs):
    """Run a function but hide everything it prints."""
    with contextlib.redirect_stdout(io.StringIO()):
        return func(*args, **kwargs)


class TestModule1Prerequisites(unittest.TestCase):
    def test_a1_has_valid_order(self):
        order, cycle = quiet(m1_prereq.check_prereqs, "A1_prerequisites.csv")
        self.assertIsNone(cycle)
        self.assertEqual(len(order), 12)

    def test_a1_order_respects_every_prerequisite(self):
        prereqs, _ = m1_prereq.read_prereqs("A1_prerequisites.csv")
        order, _ = quiet(m1_prereq.check_prereqs, "A1_prerequisites.csv")
        position = {c: i for i, c in enumerate(order)}
        for course, needed in prereqs.items():
            for p in needed:
                self.assertLess(position[p], position[course], f"{p} must precede {course}")

    def test_a2_cycle_is_detected_not_crashing(self):
        order, cycle = quiet(m1_prereq.check_prereqs, "A2_cycle_test.csv")
        self.assertIsNotNone(cycle)
        self.assertEqual(set(cycle), {"CS201", "CS202", "CS203"})
        self.assertEqual(cycle[0], cycle[-1])          # a cycle returns to its start
        self.assertNotIn("CS201", order)               # cyclic courses are not scheduled

    def test_course_with_no_prerequisites(self):
        prereqs, _ = m1_prereq.read_prereqs("A1_prerequisites.csv")
        self.assertEqual(prereqs["CS101"], [])
        self.assertEqual(prereqs["CS105"], ["CS104", "CS103"])

    def test_find_cycle_on_small_graph(self):
        self.assertIsNotNone(m1_prereq.find_cycle({"A": ["B"], "B": ["A"]}))
        self.assertIsNone(m1_prereq.find_cycle({"A": [], "B": ["A"]}))
        self.assertIsNotNone(m1_prereq.find_cycle({"A": ["A"]}))   # self-loop


class TestModule2Logic(unittest.TestCase):
    EXPECTED = {
        "R1": "CONTINGENCY", "R2": "TAUTOLOGY", "R3": "CONTRADICTION",
        "R4": "TAUTOLOGY", "R5": "CONTINGENCY", "R6": "TAUTOLOGY",
        "R7": "CONTRADICTION", "R8": "CONTINGENCY",
    }

    def test_classification_of_all_rules(self):
        summary = quiet(m2_logic.run_module2)
        for rule, expected in self.EXPECTED.items():
            self.assertTrue(summary[rule].startswith(expected), f"{rule}: {summary[rule]}")

    def classify(self, text):
        return quiet(m2_logic.check_rule, "X", text)

    def test_simple_statements(self):
        self.assertTrue(self.classify("P ∨ ¬P").startswith("TAUTOLOGY"))
        self.assertTrue(self.classify("P ∧ ¬P").startswith("CONTRADICTION"))
        self.assertTrue(self.classify("P").startswith("CONTINGENCY"))

    def test_precedence_and_before_or(self):
        # P ∨ Q ∧ R must mean P ∨ (Q ∧ R)
        tree = m2_logic.Parser(m2_logic.tokenize("P ∨ Q ∧ R")).parse()
        self.assertEqual(tree[0], "or")
        self.assertEqual(tree[2][0], "and")

    def test_implication_truth_values(self):
        tree = m2_logic.Parser(m2_logic.tokenize("P → Q")).parse()
        ev = lambda p, q: m2_logic.evaluate(tree, {"P": p, "Q": q})
        self.assertTrue(ev(True, True))
        self.assertFalse(ev(True, False))     # the only false case
        self.assertTrue(ev(False, True))
        self.assertTrue(ev(False, False))

    def test_unknown_symbol_is_rejected(self):
        with self.assertRaises(ValueError):
            m2_logic.tokenize("P & Q")

    def test_truth_table_has_16_rows(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            m2_logic.check_rule("R1", "(P ∧ R) → E")
        self.assertIn("True in 14 of 16 rows", out.getvalue())


class TestModule3ExamScheduler(unittest.TestCase):
    def setUp(self):
        self.k, self.slot = quiet(m3_exam.run_module3)
        enrollments = m3_exam.read_enrollments("A4_enrollments.csv")
        self.adj, self.causes = m3_exam.build_conflict_graph(enrollments)

    def test_minimum_is_three_slots(self):
        self.assertEqual(self.k, 3)

    def test_schedule_has_no_conflicts(self):
        self.assertTrue(m3_exam.verify(self.adj, self.slot))
        for a, b in self.causes:
            self.assertNotEqual(self.slot[a], self.slot[b])

    def test_every_subject_is_scheduled(self):
        self.assertEqual(len(self.slot), 8)

    def test_conflict_count_and_clique(self):
        self.assertEqual(len(self.causes), 12)
        self.assertEqual(len(m3_exam.max_clique(self.adj)), 3)

    def test_two_slots_is_impossible(self):
        self.assertIsNone(m3_exam.color_with_k(self.adj, 2))

    def test_edge_cases(self):
        # no conflicts -> one slot is enough
        self.assertIsNotNone(m3_exam.color_with_k({"A": set(), "B": set()}, 1))
        # a triangle needs 3
        tri = {"A": {"B", "C"}, "B": {"A", "C"}, "C": {"A", "B"}}
        self.assertIsNone(m3_exam.color_with_k(tri, 2))
        self.assertIsNotNone(m3_exam.color_with_k(tri, 3))


class TestModule4Routes(unittest.TestCase):
    def setUp(self):
        self.adj, self.edges = m4_route.read_map("A5_campus_map.csv")

    def test_shortest_distances(self):
        dist, prev = quiet(m4_route.dijkstra, self.adj, "Main Gate")
        self.assertEqual(dist["Computer Lab"], 450)
        self.assertEqual(dist["Dormitory"], 420)
        self.assertEqual(m4_route.path_to(prev, "Computer Lab"),
                         ["Main Gate", "Administration", "Library", "Computer Lab"])
        self.assertEqual(m4_route.path_to(prev, "Dormitory"),
                         ["Main Gate", "Canteen", "Dormitory"])
        self.assertEqual(dist["Main Gate"], 0)

    def test_walkways_are_two_way(self):
        self.assertEqual(self.adj["Library"]["Administration"], 120)
        self.assertEqual(self.adj["Administration"]["Library"], 120)

    def test_mst(self):
        mst, total = quiet(m4_route.kruskal, self.adj, self.edges)
        self.assertEqual(len(mst), 7)               # n - 1 edges
        self.assertEqual(total, 960)
        # the MST must connect all 8 locations
        mst_adj = {v: {} for v in self.adj}
        for a, b, w in mst:
            mst_adj[a][b] = w
            mst_adj[b][a] = w
        self.assertEqual(set(m4_route.bfs(mst_adj, "Main Gate")), set(self.adj))

    def test_bfs_and_dfs_order(self):
        self.assertEqual(m4_route.bfs(self.adj, "Main Gate"),
                         ["Main Gate", "Administration", "Canteen", "CST Building",
                          "Library", "Dormitory", "Gymnasium", "Computer Lab"])
        self.assertEqual(m4_route.dfs(self.adj, "Main Gate"),
                         ["Main Gate", "Administration", "CST Building", "Computer Lab",
                          "Dormitory", "Canteen", "Gymnasium", "Library"])

    def test_traversals_visit_everything_once(self):
        for order in (m4_route.bfs(self.adj, "Main Gate"), m4_route.dfs(self.adj, "Main Gate")):
            self.assertEqual(len(order), 8)
            self.assertEqual(len(set(order)), 8)


class TestModule5Counting(unittest.TestCase):
    def test_a6_answers(self):
        f = quiet
        self.assertEqual(f(m5_counting.permutations, 8, 5), 6720)             # C1
        self.assertEqual(f(m5_counting.combinations, 12, 4), 495)             # C2
        self.assertEqual(f(m5_counting.committee_at_least, 7, 5, 4, 2), 420)  # C3
        self.assertEqual(f(m5_counting.row_seating, 6), 720)                  # C4
        self.assertEqual(f(m5_counting.circular_seating, 6), 120)             # C5
        self.assertEqual(f(m5_counting.adjacent_pair, 6), 240)                # C6
        self.assertEqual(f(m5_counting.codes, 26, 3, 10, 2, True), 1757600)   # C7
        self.assertEqual(f(m5_counting.codes, 26, 3, 10, 2, False), 1404000)  # C8
        self.assertEqual(f(m5_counting.arrange_letters, "SCHEDULE"), 20160)   # C9
        self.assertEqual(f(m5_counting.inclusion_exclusion, 60, 35, 28, 20, 12, 9, 7, 4),
                         (59, 1))                                             # C10
        self.assertEqual(f(m5_counting.binomial_coefficient, 7, 3, 4), 35)    # C11
        self.assertEqual(f(m5_counting.pascal_row, 10),
                         [1, 10, 45, 120, 210, 252, 210, 120, 45, 10, 1])     # C12

    def test_accepts_other_numbers(self):
        self.assertEqual(quiet(m5_counting.permutations, 10, 3), 720)
        self.assertEqual(quiet(m5_counting.combinations, 5, 2), 10)
        self.assertEqual(quiet(m5_counting.arrange_letters, "MISSISSIPPI"), 34650)

    def test_edge_cases(self):
        self.assertEqual(quiet(m5_counting.combinations, 5, 0), 1)
        self.assertEqual(quiet(m5_counting.combinations, 5, 5), 1)
        self.assertEqual(quiet(m5_counting.permutations, 5, 0), 1)
        self.assertEqual(quiet(m5_counting.pascal_row, 0), [1])
        self.assertEqual(quiet(m5_counting.arrange_letters, "ABC"), 6)   # no repeats

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            quiet(m5_counting.permutations, 3, 5)
        with self.assertRaises(ValueError):
            quiet(m5_counting.combinations, 4, -1)
        with self.assertRaises(ValueError):
            quiet(m5_counting.binomial_coefficient, 7, 3, 3)

    def test_pascal_row_sums_to_power_of_two(self):
        for n in range(0, 12):
            self.assertEqual(sum(quiet(m5_counting.pascal_row, n)), 2 ** n)


if __name__ == "__main__":
    unittest.main()