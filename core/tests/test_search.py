import unittest

from core.search.binary_tree import BinaryNode, index_tree
from core.search.problem import SearchProblem, State
from core.search.a_star import a_star
from core.search.ucs import ucs
from core.search.greedy import greedy
from core.search.ida_star import ida_star


class TestSearch(unittest.TestCase):
    def setUp(self):
        c1 = BinaryNode("C:C1", is_condition=True)
        c2 = BinaryNode("C:C2", is_condition=True)

        s = BinaryNode("S:S1", is_condition=False, left=c1, cost_left=1.0)
        c1.right = c2
        c1.cost_right = 0.0

        self.problem = SearchProblem(s, index_tree(s))

    def test_astar_optimal(self):
        res = a_star(self.problem)
        self.assertEqual(res["cost"], 1.0)
        self.assertEqual(res["path"][-1], "C:C1")

    def test_ucs_same_cost(self):
        a = a_star(self.problem)
        u = ucs(self.problem)
        self.assertEqual(a["cost"], u["cost"])

    def test_greedy_runs(self):
        res = greedy(self.problem)
        self.assertIsNotNone(res)
        self.assertEqual(res["path"][-1], "C:C1")

    def test_ida_runs(self):
        res = ida_star(self.problem)
        self.assertIsNotNone(res)
        self.assertEqual(res["path"][-1], "C:C1")

    def test_heuristic_consistent(self):
        for nid, node in self.problem.node_index.items():
            h = self.problem.heuristic(State(nid))

            if node.left is not None:
                h_child = self.problem.heuristic(State(node.left.node_id))
                self.assertLessEqual(h, node.cost_left + h_child + 1e-9)

            if node.right is not None:
                h_child = self.problem.heuristic(State(node.right.node_id))
                self.assertLessEqual(h, node.cost_right + h_child + 1e-9)


if __name__ == "__main__":
    unittest.main()