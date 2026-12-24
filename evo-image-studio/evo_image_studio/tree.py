"""Immutable expression trees and genuine subtree variation.

Every intermediate value is bounded. There is no Python eval, executable
serialization, division, exponential, or logarithm in the expression language.
"""

from dataclasses import dataclass
import math
import numpy as np

ARITY = {"add": 2, "sub": 2, "mul": 2, "min": 2, "max": 2,
         "sin": 1, "abs": 1, "step": 1}
OPS = tuple(ARITY)
LIMIT = 1e6


@dataclass(frozen=True, slots=True)
class Node:
    op: str
    children: tuple = ()
    value: float = 0.0

    @property
    def size(self):
        return 1 + sum(c.size for c in self.children)

    @property
    def depth(self):
        return 1 + max((c.depth for c in self.children), default=0)

    def evaluate(self, x, y):
        if self.op == "x":
            return x
        if self.op == "y":
            return y
        if self.op == "const":
            return np.full_like(x, self.value)
        a = self.children[0].evaluate(x, y)
        if self.op == "sin":
            return np.sin(a)
        if self.op == "abs":
            return np.abs(a)
        if self.op == "step":
            return (a > 0).astype(np.float64)
        b = self.children[1].evaluate(x, y)
        if self.op == "add":
            return np.clip(a + b, -LIMIT, LIMIT)
        if self.op == "sub":
            return np.clip(a - b, -LIMIT, LIMIT)
        if self.op == "mul":
            return np.clip(a * b, -LIMIT, LIMIT)
        if self.op == "min":
            return np.minimum(a, b)
        if self.op == "max":
            return np.maximum(a, b)
        raise ValueError(f"Unknown operator: {self.op}")

    def as_dict(self):
        result = {"op": self.op}
        if self.op == "const":
            result["value"] = self.value
        elif self.children:
            result["children"] = [c.as_dict() for c in self.children]
        return result

    def __str__(self):
        if self.op == "const":
            return f"{self.value:.6g}"
        if not self.children:
            return self.op
        return f"{self.op}({', '.join(map(str, self.children))})"


def from_dict(data, *, max_depth=12, max_nodes=255):
    """Validate a bounded JSON tree before recursion or numerical evaluation."""
    count = 0

    def visit(item, depth):
        nonlocal count
        count += 1
        if depth > max_depth or count > max_nodes:
            raise ValueError("Program exceeds safe tree limits")
        if not isinstance(item, dict) or not isinstance(item.get("op"), str):
            raise ValueError("Each node must be an object with an operator")
        op = item["op"]
        allowed = {"op", "value"} if op == "const" else {"op", "children"}
        if set(item) - allowed:
            raise ValueError("Unexpected node field")
        if op == "const":
            value = item.get("value")
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Constant must be a number")
            if abs(value) > LIMIT or not math.isfinite(value):
                raise ValueError("Constant must be finite and bounded")
            return Node(op, value=float(value))
        if op not in (*ARITY, "x", "y"):
            raise ValueError(f"Unsupported operator: {op}")
        children = item.get("children", [])
        if not isinstance(children, list) or len(children) != ARITY.get(op, 0):
            raise ValueError("Wrong operator arity")
        return Node(op, tuple(visit(child, depth + 1) for child in children))

    return visit(data, 1)


def paths(node):
    yield ()
    for i, child in enumerate(node.children):
        for path in paths(child):
            yield (i,) + path


def subtree(node, path):
    for i in path:
        node = node.children[i]
    return node


def replace(node, path, replacement):
    if not path:
        return replacement
    children = list(node.children)
    children[path[0]] = replace(children[path[0]], path[1:], replacement)
    return Node(node.op, tuple(children), node.value)


def random_tree(rng, depth, full=False):
    if depth <= 1 or (not full and rng.random() < 0.3):
        choice = int(rng.integers(3))
        return Node(("x", "y")[choice]) if choice < 2 else Node("const", value=float(rng.uniform(-4, 4)))
    op = OPS[int(rng.integers(len(OPS)))]
    return Node(op, tuple(random_tree(rng, depth - 1, full) for _ in range(ARITY[op])))


def within(node, max_depth, max_nodes):
    return node.depth <= max_depth and node.size <= max_nodes


def crossover(a, b, rng, max_depth, max_nodes):
    """One offspring; root/terminal/function replacement are all supported."""
    a_paths, b_paths = list(paths(a)), list(paths(b))
    for _ in range(6):
        path = a_paths[int(rng.integers(len(a_paths)))]
        donor = subtree(b, b_paths[int(rng.integers(len(b_paths)))])
        child = replace(a, path, donor)
        if within(child, max_depth, max_nodes):
            return child
    return a


def mutate(node, rng, max_depth, max_nodes):
    all_paths = list(paths(node))
    for _ in range(6):
        path = all_paths[int(rng.integers(len(all_paths)))]
        selected = subtree(node, path)
        mode = rng.random()
        if mode < 0.25:
            constants = [p for p in all_paths if subtree(node, p).op == "const"]
            if constants:
                path = constants[int(rng.integers(len(constants)))]
                old = subtree(node, path).value
                replacement = Node("const", value=float(np.clip(old + rng.normal(0, 0.5), -16, 16)))
            else:
                replacement = random_tree(rng, 2)
        elif mode < 0.4 and selected.children:
            replacement = selected.children[int(rng.integers(len(selected.children)))]
        elif mode < 0.6 and selected.children:
            choices = [op for op in OPS if ARITY[op] == len(selected.children) and op != selected.op]
            replacement = Node(choices[int(rng.integers(len(choices)))], selected.children)
        else:
            remaining = max_depth - len(path)
            replacement = random_tree(rng, min(remaining, int(rng.integers(1, 5))))
        child = replace(node, path, replacement)
        if within(child, max_depth, max_nodes):
            return child
    return node
