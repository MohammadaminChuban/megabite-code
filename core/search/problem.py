from dataclasses import dataclass

from core.search.binary_tree import BinaryNode


@dataclass(frozen=True)
class State:
    node_id: str


@dataclass(frozen=True)
class Action:
    name: str  # "LEFT" or "RIGHT"


class SearchProblem:
    def __init__(self, root: BinaryNode, node_index: dict[str, BinaryNode]):
        self.root = root
        self.node_index = node_index

    def initial_state(self) -> State:
        return State(self.root.node_id)

    def actions(self, state: State) -> list[Action]:
        node = self.node_index[state.node_id]
        acts = []

        if node.left is not None:
            acts.append(Action("LEFT"))
        if node.right is not None:
            acts.append(Action("RIGHT"))

        return acts

    def result(self, state: State, action: Action) -> State:
        node = self.node_index[state.node_id]

        if action.name == "LEFT":
            return State(node.left.node_id)

        return State(node.right.node_id)

    def step_cost(self, state: State, action: Action) -> float:
        node = self.node_index[state.node_id]
        return node.cost_left if action.name == "LEFT" else node.cost_right

    def is_goal(self, state: State) -> bool:
        return self.node_index[state.node_id].is_condition

    def heuristic(self, state: State) -> float:
        node = self.node_index[state.node_id]

        if node.is_condition:
            return 0.0

        if node.left is None:
            return 0.0

        return node.cost_left