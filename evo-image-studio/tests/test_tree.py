"""Safety and variation tests for the small expression language."""

import unittest
from unittest.mock import Mock

import numpy as np

from evo_image_studio.io import grid
from evo_image_studio.tree import (
    ARITY, LIMIT, Node, crossover, from_dict, mutate, paths, random_tree,
    replace, subtree, within,
)


class TreeTests(unittest.TestCase):
    def test_all_operations_on_adversarial_bounded_inputs(self):
        x, y = grid(9, 11)
        for op, arity in ARITY.items():
            for value in (-LIMIT, 0.0, LIMIT):
                with self.subTest(op=op, value=value):
                    tree = Node(op, tuple(Node("const", value=value) for _ in range(arity)))
                    with np.errstate(all="raise"):
                        actual = tree.evaluate(x, y)
                    self.assertEqual(actual.shape, x.shape)
                    self.assertTrue(np.isfinite(actual).all())
                    self.assertLessEqual(float(np.abs(actual).max()), LIMIT)

    def test_maximum_valid_full_tree_and_deep_tree_remain_finite(self):
        tree = Node("const", value=LIMIT)
        for _ in range(7):
            tree = Node("mul", (tree, tree))
        self.assertEqual(tree.size, 255)
        tree = from_dict(tree.as_dict())
        x, y = grid(7, 7)
        with np.errstate(all="raise"):
            np.testing.assert_array_equal(tree.evaluate(x, y), np.full_like(x, LIMIT))
        deep = Node("const", value=-LIMIT)
        for i in range(11):
            deep = Node("abs" if i % 2 else "sin", (deep,))
        self.assertEqual(deep.depth, 12)
        self.assertTrue(np.isfinite(from_dict(deep.as_dict()).evaluate(x, y)).all())

    def test_random_initialization_obeys_requested_depth(self):
        rng = np.random.default_rng(918)
        for depth in range(1, 8):
            for full in (False, True):
                for _ in range(12):
                    tree = random_tree(rng, depth, full)
                    self.assertLessEqual(tree.depth, depth)
                    self.assertLessEqual(tree.size, 2**depth - 1)
                    self.assertEqual(tree, from_dict(tree.as_dict()))

    def test_variation_preserves_limits_and_parent_immutability(self):
        rng = np.random.default_rng(7821)
        a, b = Node("x"), Node("y")
        seen = set()
        for _ in range(250):
            old_a, old_b = a.as_dict(), b.as_dict()
            child = crossover(a, b, rng, max_depth=5, max_nodes=21)
            child = mutate(child, rng, max_depth=5, max_nodes=21)
            self.assertTrue(within(child, 5, 21))
            self.assertEqual(a.as_dict(), old_a)
            self.assertEqual(b.as_dict(), old_b)
            seen.add(str(child))
            a, b = b, child
        self.assertGreater(len(seen), 15, "Variation must produce different expressions")

    def test_root_replacement_is_real_crossover(self):
        a = Node("sin", (Node("x"),))
        b = Node("mul", (Node("y"), Node("const", value=2.5)))
        rng = Mock()
        rng.integers.side_effect = [0, 0]
        self.assertEqual(crossover(a, b, rng, 5, 20), b)
        self.assertEqual(a, Node("sin", (Node("x"),)))

    def test_mutation_can_replace_a_terminal_root(self):
        rng = Mock()
        rng.integers.side_effect = [0, 1, 2]
        rng.random.return_value = 0.9
        rng.uniform.return_value = 1.25
        self.assertEqual(mutate(Node("x"), rng, 5, 20), Node("const", value=1.25))

    def test_paths_and_function_subtree_replacement(self):
        original = Node("add", (Node("sin", (Node("x"),)), Node("y")))
        self.assertEqual(list(paths(original)), [(), (0,), (0, 0), (1,)])
        self.assertEqual(subtree(original, (0, 0)), Node("x"))
        self.assertEqual(replace(original, (0,), Node("const", value=0.5)),
                         Node("add", (Node("const", value=0.5), Node("y"))))

    def test_reject_unsafe_or_malformed_nodes(self):
        cases = [None, [], {}, {"op": 1}, {"op": "__import__"},
                 {"op": "x", "value": 3}, {"op": "sin", "children": []},
                 {"op": "mul", "children": [{"op": "x"}]},
                 {"op": "x", "children": [{"op": "y"}]},
                 {"op": "const", "value": True}, {"op": "const", "value": "1"},
                 {"op": "const", "value": float("nan")},
                 {"op": "const", "value": float("inf")},
                 {"op": "const", "value": LIMIT + 1},
                 {"op": "const", "value": 10**400},
                 {"op": "sin", "children": "x"},
                 {"op": "const", "value": 0, "code": "print('unsafe')"}]
        for data in cases:
            with self.subTest(data=str(data)[:100]):
                with self.assertRaises(ValueError):
                    from_dict(data)

    def test_reject_excess_depth_and_nodes(self):
        deep = {"op": "x"}
        for _ in range(12):
            deep = {"op": "sin", "children": [deep]}
        wide = {"op": "x"}
        for _ in range(8):
            wide = {"op": "add", "children": [wide, wide]}
        for data in (deep, wide):
            with self.assertRaises(ValueError):
                from_dict(data)


if __name__ == "__main__":
    unittest.main()
