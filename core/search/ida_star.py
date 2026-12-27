import time

from core.search.problem import SearchProblem


def ida_star(problem: SearchProblem):
    t0 = time.perf_counter()
    start = problem.initial_state()
    threshold = problem.heuristic(start)
    expanded = 0

    def search(state, g, threshold, path):
        nonlocal expanded

        f = g + problem.heuristic(state)

        if f > threshold:
            return None, f

        if problem.is_goal(state):
            return (path + [state.node_id], g), None

        expanded += 1
        min_threshold = float("inf")

        for action in problem.actions(state):
            nxt = problem.result(state, action)
            cost = problem.step_cost(state, action)

            result, new_t = search(
                nxt,
                g + cost,
                threshold,
                path + [state.node_id],
            )

            if result is not None:
                return result, None

            if new_t is not None:
                min_threshold = min(min_threshold, new_t)

        return None, min_threshold

    while True:
        result, new_t = search(start, 0.0, threshold, [])

        if result is not None:
            path, cost = result
            return {
                "path": path,
                "cost": cost,
                "expanded": expanded,
                "elapsed_ms": (time.perf_counter() - t0) * 1000,
            }

        if new_t == float("inf"):
            return None

        threshold = new_t