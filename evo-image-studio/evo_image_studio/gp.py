"""Small, deterministic, full-grid genetic programming with affine calibration."""

from dataclasses import asdict, dataclass
from time import perf_counter
import numpy as np
from .tree import Node, random_tree, crossover, mutate, within
from .io import grid
from .metrics import measure


@dataclass(frozen=True)
class Config:
    population: int = 96
    generations: int = 120
    seed: int = 11
    max_depth: int = 7
    max_nodes: int = 63
    elitism: int = 3
    crossover_rate: float = 0.8
    mutation_rate: float = 0.4
    parsimony: float = 2e-6
    patience: int = 50
    spatial_init: bool = True

    def validate(self):
        if not isinstance(self.spatial_init, bool):
            raise ValueError("spatial_init must be a boolean")
        integer_bounds = {"population": (4, 10000), "generations": (0, 100000),
                          "seed": (0, 2**32 - 1), "max_depth": (2, 10),
                          "max_nodes": (3, 255), "elitism": (1, self.population - 1),
                          "patience": (0, 100000)}
        for key, (low, high) in integer_bounds.items():
            value = getattr(self, key)
            if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
                raise ValueError(f"{key} must be an integer from {low} to {high}")
        for key in ("crossover_rate", "mutation_rate", "parsimony"):
            value = getattr(self, key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1 or not np.isfinite(value):
                raise ValueError(f"{key} must be finite and in [0, 1]")

    def as_dict(self):
        return asdict(self)


def calibrate(feature, target):
    """Solve two scalar coefficients, then clip. Tree structure remains evolved.

    Least squares is optimal before clipping, not necessarily after clipping.
    A constant feature receives the target mean, including non-midgray images.
    """
    fm, tm = float(feature.mean()), float(target.mean())
    centered = feature - fm
    variance = float(np.mean(centered * centered))
    if variance < 1e-12:
        return 0.0, tm
    scale = float(np.mean(centered * (target - tm)) / variance)
    return scale, tm - scale * fm


def evolve(target, config=None, progress=None):
    config = config or Config()
    config.validate()
    target = np.asarray(target, dtype=np.float64)
    if target.ndim != 2 or min(target.shape) < 7 or max(target.shape) > 256:
        raise ValueError("Target must be a 7..256 pixel grayscale array")
    if not np.isfinite(target).all() or target.min() < 0 or target.max() > 1:
        raise ValueError("Target intensities must be finite and in [0, 1]")
    started = perf_counter()
    rng = np.random.default_rng(config.seed)
    x, y = grid(target.shape[1], target.shape[0])
    # Generic, target-independent seeds; subsequent evolution changes structures.
    population = [Node("x"), Node("y"), Node("const", value=0.0)]
    if config.spatial_init:
        sx, sy = Node("x"), Node("y")
        radius2 = Node("add", (Node("mul", (sx, sx)), Node("mul", (sy, sy))))
        candidates = [Node("mul", (sx, sx)), Node("mul", (sy, sy)), radius2]
        for coordinate in (sx, sy, radius2):
            for _ in range(4):
                frequency = Node("const", value=float(rng.uniform(1, 16)))
                phase = Node("const", value=float(rng.uniform(-np.pi, np.pi)))
                candidates.append(Node("sin", (Node("add", (Node("mul", (frequency, coordinate)), phase)),)))
        for candidate in candidates:
            if len(population) < config.population and within(candidate, config.max_depth, config.max_nodes):
                population.append(candidate)
    while len(population) < config.population:
        # Even a unary tree needs `depth` nodes; honor tiny user node budgets.
        depth = 2 + len(population) % (min(5, config.max_depth, config.max_nodes) - 1)
        tree = random_tree(rng, depth, full=len(population) % 2 == 0)
        if within(tree, config.max_depth, config.max_nodes):
            population.append(tree)
    best_mse = float("inf")
    best_generation, evaluations = 0, 0
    history = []
    best_program, best_prediction = None, None
    stop_reason = "generation_budget"

    for generation in range(config.generations + 1):
        losses, fits = [], []
        for tree in population:
            feature = tree.evaluate(x, y)
            scale, offset = calibrate(feature, target)
            prediction = np.clip(scale * feature + offset, 0, 1)
            mse = float(np.mean((target - prediction) ** 2))
            losses.append(mse + config.parsimony * tree.size)
            fits.append((mse, scale, offset))
        evaluations += len(population)
        # Archive minimum unpenalized full-grid MSE; selection controls bloat.
        index = min(range(len(population)), key=lambda i: (fits[i][0], population[i].size))
        tree, (mse, scale, offset) = population[index], fits[index]
        if mse < best_mse:
            best_mse, best_generation = mse, generation
            best_program = {"schema_version": 1, "kind": "studio-gp", "tree": tree.as_dict(),
                            "scale": scale, "offset": offset, "training_shape": list(target.shape)}
            best_prediction = np.clip(scale * tree.evaluate(x, y) + offset, 0, 1)
            best_nodes, best_depth = tree.size, tree.depth
        row = {"generation": generation, "mse": best_mse, "nodes": best_nodes,
               "depth": best_depth, "evaluations": evaluations, "elapsed_seconds": perf_counter() - started}
        history.append(row)
        if progress:
            progress(row)
        if config.patience and generation - best_generation >= config.patience:
            stop_reason = "patience"
            break
        if generation == config.generations:
            break
        ranked = sorted(range(len(population)), key=lambda i: losses[i])
        next_population = [population[i] for i in ranked[:config.elitism]]

        def select():
            candidates = rng.choice(len(population), size=3, replace=False)
            return population[min(candidates, key=lambda i: losses[i])]

        while len(next_population) < config.population:
            child = select()
            if rng.random() < config.crossover_rate:
                child = crossover(child, select(), rng, config.max_depth, config.max_nodes)
            if rng.random() < config.mutation_rate:
                child = mutate(child, rng, config.max_depth, config.max_nodes)
            next_population.append(child)
        population = next_population

    elapsed = perf_counter() - started
    return {"program": best_program, "reconstruction": best_prediction, "history": history,
            "elapsed_seconds": elapsed, "nodes": best_nodes, "depth": best_depth,
            "evaluations": evaluations, "best_generation": best_generation,
            "stop_reason": stop_reason, **measure(target, best_prediction)}
