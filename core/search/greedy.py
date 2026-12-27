import heapq
import itertools
import time

from core.search.problem import SearchProblem


def greedy(problem: SearchProblem):
    t0 = time.perf_counter()
    start = problem.initial_state()
    counter = itertools.count()

    open_heap = [(problem.heuristic(start), next(counter), start)]
    visited = set()
    parent = {start.node_id: None}
    expanded = 0

    while open_heap:
        h, _, state = heapq.heappop(open_heap)

        if state.node_id in visited:
            continue

        visited.add(state.node_id)

        if problem.is_goal(state):
            path = []
            actions = []
            total_cost = 0.0
            cur = state.node_id

            while cur is not None:
                path.append(cur)
                p = parent.get(cur)

                if p is None:
                    break

                parent_id, action_name, edge_cost = p
                actions.append(action_name)
                total_cost += edge_cost
                cur = parent_id

            return {
                "path": list(reversed(path)),
                "actions": list(reversed(actions)),
                "cost": total_cost,
                "expanded": expanded,
                "elapsed_ms": (time.perf_counter() - t0) * 1000,
            }

        expanded += 1

        for action in problem.actions(state):
            nxt = problem.result(state, action)

            if nxt.node_id not in visited:
                cost = problem.step_cost(state, action)
                parent[nxt.node_id] = (state.node_id, action.name, cost)

                heapq.heappush(
                    open_heap,
                    (problem.heuristic(nxt), next(counter), nxt)
                )

    return None