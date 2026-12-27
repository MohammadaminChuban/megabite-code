from core.search.binary_tree import (
    graph_to_binary_tree,
    likelihood_to_cost,
    index_tree,
)
from core.search.problem import SearchProblem
from core.search.a_star import a_star
from core.search.ucs import ucs
from core.search.greedy import greedy
from core.search.ida_star import ida_star

from apps.knowledge.models import Symptom, PresentInEdge, Condition


def build_problem(symptom_uuid: str) -> SearchProblem:
    symptom = Symptom.objects.get(uuid=symptom_uuid)

    edges = list(
        PresentInEdge.objects
        .filter(symptom=symptom)
        .select_related("condition")
    )

    if not edges:
        raise ValueError(f"Symptom has no conditions: {symptom.name}")

    s_key = f"S:{symptom.uuid}"
    adjacency = {s_key: []}

    for e in edges:
        c_key = f"C:{e.condition.snomed_id}"
        cost = likelihood_to_cost(e.likelihood_condition_given_symptom)
        adjacency[s_key].append((c_key, cost))

    condition_ids = {
        f"C:{x}"
        for x in Condition.objects.values_list("snomed_id", flat=True)
    }

    root = graph_to_binary_tree(s_key, adjacency, condition_ids)
    return SearchProblem(root, index_tree(root))


def run_algorithm(symptom_uuid: str, algorithm: str):
    problem = build_problem(symptom_uuid)

    runners = {
        "astar": a_star,
        "ucs": ucs,
        "greedy": greedy,
        "idastar": ida_star,
    }

    if algorithm not in runners:
        raise ValueError(f"Unknown algorithm: {algorithm}")

    return runners[algorithm](problem)