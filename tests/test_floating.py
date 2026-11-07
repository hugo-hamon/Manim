import unittest

import numpy as np
from manim import Dot, Line, VGroup

from components.floating import FloatingGraph


def graph() -> VGroup:
    """Crée un graphe minimal pour tester le mouvement et les arêtes."""
    return VGroup(VGroup(Line([-1, 0, 0], [1, 0, 0])), VGroup(Dot([-1, 0, 0]), Dot([1, 0, 0])))


class FloatingTests(unittest.TestCase):
    def test_amplitude_and_loop(self) -> None:
        """L'amplitude est proportionnelle, bornée et sans dérive au raccord."""
        animations = [FloatingGraph(graph(), [(0, 1)], amplitude=a) for a in (0, 0.05, 0.1)]
        for animation in animations:
            animation.begin()
        for alpha in np.linspace(0, 1, 31):
            positions = []
            for animation in animations:
                animation.interpolate(float(alpha))
                positions.append(np.array([n.get_center() for n in animation.mobject[1]]))
            np.testing.assert_allclose(
                positions[2] - positions[0], 2 * (positions[1] - positions[0]), atol=1e-12
            )
            self.assertLessEqual(np.max(np.linalg.norm(positions[2] - positions[0], axis=1)), 0.1)
        np.testing.assert_allclose(positions[2], positions[0], atol=1e-12)

    def test_edges_and_repeatability(self) -> None:
        """Les arêtes suivent les nœuds même en réévaluant une image dans le désordre."""
        animation = FloatingGraph(graph(), [(0, 1)])
        animation.begin()
        animation.interpolate(0.3)
        expected = animation.mobject.get_all_points().copy()
        animation.interpolate(0.7)
        animation.interpolate(0.3)
        np.testing.assert_allclose(animation.mobject.get_all_points(), expected)
        edge = animation.mobject[0][0]
        np.testing.assert_allclose(edge.get_start(), animation.mobject[1][0].get_center())
        np.testing.assert_allclose(edge.get_end(), animation.mobject[1][1].get_center())
