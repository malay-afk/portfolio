"""Reproducible optimization, portable programs, and safe input boundaries."""

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
from PIL import Image

from evo_image_studio.gp import Config, calibrate, evolve
from evo_image_studio.io import (
    grid, load_image, load_program, render, save_json, save_run, validate_program,
)


def example_program():
    return {"schema_version": 1, "kind": "studio-gp",
            "tree": {"op": "add", "children": [
                {"op": "sin", "children": [{"op": "x"}]},
                {"op": "const", "value": 0.12345678901234568}]},
            "scale": 0.23456789012345678, "offset": 0.4567890123456789,
            "training_shape": [9, 13]}


class OptimizationTests(unittest.TestCase):
    def test_same_seed_reproduces_program_history_and_pixels(self):
        x, y = grid(11, 9)
        target = (np.sin(4 * x) * np.cos(3 * y) + 1) / 2
        config = Config(population=16, generations=7, seed=91, patience=0)
        a, b = evolve(target, config), evolve(target, config)
        self.assertEqual(a["program"], b["program"])
        np.testing.assert_array_equal(a["reconstruction"], b["reconstruction"])
        without_time = lambda result: [{k: v for k, v in row.items() if k != "elapsed_seconds"}
                                       for row in result["history"]]
        self.assertEqual(without_time(a), without_time(b))
        for key in ("mse", "psnr", "ssim", "nodes", "depth", "evaluations", "best_generation", "stop_reason"):
            self.assertEqual(a[key], b[key], key)
        self.assertEqual(a["evaluations"], 16 * 8)
        self.assertEqual(len(a["history"]), 8)
        self.assertTrue(all(after["mse"] <= before["mse"]
                            for before, after in zip(a["history"], a["history"][1:])))

    def test_seed_changes_nontrivial_search_trajectory(self):
        x, y = grid(9, 9)
        target = (np.sin(5 * x + 3 * y) + 1) / 2
        config = Config(population=12, generations=4, patience=0)
        a, b = evolve(target, replace(config, seed=19)), evolve(target, replace(config, seed=71))
        self.assertNotEqual(a["program"], b["program"])

    def test_nonmidgray_constant_and_affine_gradient(self):
        x, _ = grid(9, 9)
        config = Config(population=4, generations=0)
        for target in (np.full_like(x, 0.17), 0.3 * x + 0.6):
            result = evolve(target, config)
            self.assertLess(result["mse"], 1e-28)
            self.assertEqual(result["evaluations"], 4)
            np.testing.assert_array_equal(render(result["program"]), result["reconstruction"])
        self.assertEqual(calibrate(np.ones_like(x), np.full_like(x, 0.25)), (0.0, 0.25))

    def test_patience_stops_after_stalled_generations(self):
        result = evolve(np.full((9, 9), 0.5),
                        Config(population=8, generations=20, seed=3, patience=2))
        self.assertEqual(result["stop_reason"], "patience")
        self.assertEqual(result["history"][-1]["generation"], 2)
        self.assertEqual(result["evaluations"], 24)

    def test_tight_program_limits_hold_through_evolution(self):
        x, y = grid(9, 9)
        result = evolve(np.clip(x * y + 0.4, 0, 1),
                        Config(population=10, generations=5, max_depth=2, max_nodes=3, patience=0))
        for row in result["history"]:
            self.assertLessEqual(row["nodes"], 3)
            self.assertLessEqual(row["depth"], 2)

    def test_tiny_node_budget_with_large_depth_initializes(self):
        # A full tree's requested depth must never exceed its node budget.
        for spatial in (True, False):
            result = evolve(np.full((9, 9), 0.4), Config(population=16, generations=2,
                            max_depth=7, max_nodes=3, spatial_init=spatial))
            self.assertLessEqual(result["nodes"], 3)

    def test_bad_configuration_rejected(self):
        cases = [("population", 3), ("population", True), ("seed", -1),
                 ("generations", -1), ("max_depth", 11), ("max_nodes", 2),
                 ("elitism", 0), ("elitism", 96), ("patience", -1),
                 ("crossover_rate", float("nan")), ("mutation_rate", 1.1),
                 ("parsimony", -0.01), ("parsimony", "bad"),
                 ("crossover_rate", True), ("mutation_rate", 10**400)]
        for key, value in cases:
            with self.subTest(key=key, value=str(value)[:30]):
                with self.assertRaises(ValueError):
                    replace(Config(), **{key: value}).validate()

    def test_bad_targets_rejected(self):
        for target in (np.zeros(7), np.zeros((7, 7, 1)), np.zeros((6, 7)),
                       np.zeros((257, 7)), np.full((7, 7), np.inf),
                       np.full((7, 7), np.nan), np.full((7, 7), -0.1), np.full((7, 7), 1.1)):
            with self.subTest(shape=target.shape):
                with self.assertRaises(ValueError):
                    evolve(target, Config(population=4, generations=0))


class ProgramIOTests(unittest.TestCase):
    def test_json_roundtrip_preserves_floats_and_render_exactly(self):
        program = example_program()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "program.json"
            save_json(path, program)
            saved = load_program(path)
            self.assertEqual(saved, program)
            np.testing.assert_array_equal(render(saved), render(program))
            self.assertEqual(render(saved).shape, (9, 13))
            larger = render(saved, width=27, height=17)
            self.assertEqual(larger.shape, (17, 27))
            self.assertTrue(np.isfinite(larger).all())

    def test_saved_run_contains_exact_arrays_and_refuses_replacement(self):
        target = np.linspace(0, 1, 81).reshape(9, 9)
        config = Config(population=8, generations=2, patience=0)
        result = evolve(target, config)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "run"
            save_run(output, result, target, config.as_dict())
            np.testing.assert_array_equal(np.load(output / "target.npy", allow_pickle=False), target)
            np.testing.assert_array_equal(np.load(output / "reconstruction.npy", allow_pickle=False),
                                          render(load_program(output / "program.json")))
            for name in ("target.png", "reconstruction.png", "metrics.json", "history.csv", "config.json"):
                self.assertTrue((output / name).is_file(), name)
            before = {p.name: p.read_bytes() for p in output.iterdir()}
            with self.assertRaises(FileExistsError):
                save_run(output, result, target, config.as_dict())
            self.assertEqual(before, {p.name: p.read_bytes() for p in output.iterdir()})

    def test_invalid_program_metadata_rejected(self):
        edits = [("schema_version", True), ("schema_version", 2), ("kind", "eval"),
                 ("scale", True), ("offset", "0"), ("scale", float("nan")),
                 ("offset", float("inf")), ("scale", 10**400), ("offset", 1e13),
                 ("training_shape", [9]), ("training_shape", [True, 9]),
                 ("training_shape", [6, 9]), ("training_shape", [9.0, 9]),
                 ("training_shape", [9, 2049])]
        for key, value in edits:
            program = example_program()
            program[key] = value
            with self.subTest(key=key, value=str(value)[:30]):
                with self.assertRaises(ValueError):
                    validate_program(program)
        for bad in (None, [], "print('unsafe')"):
            with self.assertRaises(ValueError):
                validate_program(bad)

    def test_program_file_limits_malformed_json_and_nan(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            for content in ("{" , " " * 100_001, "[" * 2000 + "]" * 2000,
                            json.dumps({**example_program(), "scale": float("nan")})):
                path.write_text(content, encoding="utf-8")
                with self.subTest(size=len(content)):
                    with self.assertRaises(ValueError):
                        load_program(path)

    def test_grid_and_render_dimension_validation(self):
        for width, height in ((6, 7), (7, 2049), (True, 9), (9, 7.5)):
            with self.assertRaises(ValueError):
                grid(width, height)
            with self.assertRaises(ValueError):
                render(example_program(), width, height)

    def test_image_preprocessing_white_alpha_and_luminance(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.png"
            rgba = np.zeros((7, 7, 4), dtype=np.uint8)
            Image.fromarray(rgba).save(path)
            np.testing.assert_array_equal(load_image(path, 7), np.ones((7, 7)))
            rgba[:, :, :] = [255, 0, 0, 255]
            Image.fromarray(rgba).save(path)
            np.testing.assert_allclose(load_image(path, 7), 76 / 255, rtol=0, atol=0)
            for size in (True, 6, 257, 9.0):
                with self.assertRaises(ValueError):
                    load_image(path, size)


if __name__ == "__main__":
    unittest.main()
