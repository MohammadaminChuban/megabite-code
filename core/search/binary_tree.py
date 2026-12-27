from dataclasses import dataclass
from typing import Optional, Dict, List, Tuple

COST_TABLE = {
    "very_high": 1.0,
    "high": 2.0,
    "medium": 3.0,
    "low": 4.0,
    "rare": 5.0,
    "zero": 6.0,
}


@dataclass
class BinaryNode:
    node_id: str
    is_condition: bool = False
    left: Optional["BinaryNode"] = None
    right: Optional["BinaryNode"] = None
    cost_left: float = 0.0
    cost_right: float = 0.0


def likelihood_to_cost(likelihood: str) -> float:
    return COST_TABLE.get(likelihood, 5.0)


def graph_to_binary_tree(
    root_node_id: str,
    adjacency: Dict[str, List[Tuple[str, float]]],
    condition_node_ids: set,
) -> BinaryNode:
    def build(nid: str, is_cond: bool) -> BinaryNode:
        node = BinaryNode(node_id=nid, is_condition=is_cond)

        if is_cond:
            return node

        children = adjacency.get(nid, [])
        if not children:
            return node

        children_sorted = sorted(children, key=lambda x: x[1])
        first_id, first_cost = children_sorted[0]

        node.left = build(first_id, first_id in condition_node_ids)
        node.cost_left = first_cost

        prev = node.left
        for cid, ccost in children_sorted[1:]:
            sib = build(cid, cid in condition_node_ids)
            prev.right = sib
            prev.cost_right = 0.0
            prev = sib

        return node

    return build(root_node_id, root_node_id in condition_node_ids)


def index_tree(root: BinaryNode) -> Dict[str, BinaryNode]:
    idx = {}

    def dfs(n: Optional[BinaryNode]):
        if n is None:
            return
        idx[n.node_id] = n
        dfs(n.left)
        dfs(n.right)

    dfs(root)
    return idx