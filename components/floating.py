from collections.abc import Callable, Sequence

import numpy as np
from manim import Animation, VGroup, linear


class FloatingGraph(Animation):
    def __init__(
        self,
        graph: VGroup,
        links: Sequence[tuple[int, int]],
        *,
        amplitude: float = 0.10,
        seed: int = 18,
        target: VGroup | None = None,
        blend: Callable[[float], float] | None = None,
        representatives: Sequence[int] | None = None,
        run_time: float = 16,
    ) -> None:
        """Anime [arêtes, nœuds] avec un déplacement maximal en unités Manim."""
        if not np.isfinite(amplitude) or amplitude < 0:
            raise ValueError("amplitude doit être finie et positive ou nulle")
        count = len(graph[1])
        self.links = tuple(links)
        if len(self.links) != len(graph[0]):
            raise ValueError("Une paire de nœuds est nécessaire pour chaque arête")
        self.representatives = tuple(range(count) if representatives is None else representatives)
        if len(self.representatives) != count or any(
            not 0 <= i < count for i in self.representatives
        ):
            raise ValueError("Les représentants doivent désigner les nœuds du graphe")
        if any(not 0 <= i < count for pair in self.links for i in pair):
            raise ValueError("Une arête référence un nœud absent")
        self.amplitude = amplitude
        self.seed = seed
        self.target = graph.copy() if target is None else target.copy()
        self.blend = blend
        rng = np.random.default_rng(seed)
        self.phases = rng.uniform(0, 2 * np.pi, (count, 2))
        self.frequencies = rng.integers(1, 3, (count, 2))
        self.strengths = rng.uniform(0.65, 1, (count, 1))
        super().__init__(graph, run_time=run_time, rate_func=linear)

    def interpolate_mobject(self, alpha: float) -> None:
        """Repart de la géométrie initiale pour éviter toute dérive cumulative."""
        weight = 0.0 if self.blend is None else float(np.clip(self.blend(alpha), 0, 1))
        for current, source, destination in zip(
            self.mobject.family_members_with_points(),
            self.starting_mobject.family_members_with_points(),
            self.target.family_members_with_points(),
            strict=True,
        ):
            current.interpolate(source, destination, weight)
        # Chaque coordonnée est bornée par amplitude / sqrt(2), donc la norme par amplitude.
        offsets = (
            self.amplitude
            * self.strengths
            / (2 * np.sqrt(2))
            * (np.sin(2 * np.pi * self.frequencies * alpha + self.phases) - np.sin(self.phases))
        )
        for i, node in enumerate(self.mobject[1]):
            drift = (1 - weight) * offsets[i] + weight * offsets[self.representatives[i]]
            node.shift(np.array([*drift, 0]))
        for edge, (a, b) in zip(self.mobject[0], self.links, strict=True):
            start, end = self.mobject[1][a].get_center(), self.mobject[1][b].get_center()
            if np.linalg.norm(end - start) > 1e-7:
                edge.put_start_and_end_on(start, end)
