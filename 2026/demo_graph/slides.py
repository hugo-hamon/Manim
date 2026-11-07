from manim import DOWN, LEFT, RIGHT, Create, FadeIn, Line, MathTex, VGroup
from manim_slides import Slide

from components.graphs import labeled_node


class TriangleSlides(Slide):
    def construct(self) -> None:
        """Présente un triangle en deux étapes contrôlées par l'orateur."""
        nodes = VGroup(
            labeled_node("v_1").shift(2.5 * LEFT + 0.8 * DOWN),
            labeled_node("v_2").shift(2.5 * RIGHT + 0.8 * DOWN),
            labeled_node("v_3").shift(1.7 * -DOWN),
        )
        edges = VGroup(
            Line(nodes[0], nodes[1], buff=0.48),
            Line(nodes[1], nodes[2], buff=0.48),
            Line(nodes[2], nodes[0], buff=0.48),
        )

        self.play(Create(edges), FadeIn(nodes))
        self.next_slide()

        formula = MathTex(r"|V| = 3,\qquad |E| = 3").to_edge(DOWN, buff=0.9)
        self.play(FadeIn(formula))
        self.next_slide()
