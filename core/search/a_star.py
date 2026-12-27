import heapq
import itertools
import time

from core.search.problem import SearchProblem


def a_star(problem: SearchProblem):
    t0 = time.perf_counter()
    start = problem.initial_state()
    counter = itertools.count()

    open_heap = []
    heapq.heappush(
        open_heap,
        (problem.heuristic(start), 0.0, next(counter), start, [], [])
    )

    best_g = {start.node_id: 0.0}
    expanded = 0

    while open_heap:
        f, g, _, state, path_nodes, path_actions = heapq.heappop(open_heap)

        if problem.is_goal(state):
            return {
                "path": path_nodes + [state.node_id],
                "actions": path_actions,
                "cost": g,
                "expanded": expanded,
                "elapsed_ms": (time.perf_counter() - t0) * 1000,
            }

        if g > best_g.get(state.node_id, float("inf")):
            continue

        expanded += 1

        for action in problem.actions(state):
            nxt = problem.result(state, action)
            ng = g + problem.step_cost(state, action)

            if ng < best_g.get(nxt.node_id, float("inf")):
                best_g[nxt.node_id] = ng
                nf = ng + problem.heuristic(nxt)

                heapq.heappush(
                    open_heap,
                    (
                        nf,
                        ng,
                        next(counter),
                        nxt,
                        path_nodes + [state.node_id],
                        path_actions + [action.name],
                    ),
                )

    return None