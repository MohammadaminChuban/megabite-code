from core.search.a_star import a_star
from core.search.problem import SearchProblem


class _NoHeuristicProblem(SearchProblem):
    def heuristic(self, state):
        return 0.0


def ucs(problem: SearchProblem):
    return a_star(_NoHeuristicProblem(problem.root, problem.node_index))

