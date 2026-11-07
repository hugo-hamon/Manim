from manim import DOWN, LEFT, RIGHT, Create, FadeIn, LaggedStart, Line, MathTex, Scene, VGroup

from components.graphs import labeled_node


class TriangleGraph(Scene):
    def construct(self) -> None:
        """Construit un triangle et présente une première propriété."""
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
        formula = MathTex(r"|V| = 3,\qquad |E| = 3").to_edge(DOWN, buff=0.9)

        self.play(Create(edges), LaggedStart(*(FadeIn(node) for node in nodes), lag_ratio=0.2))
        self.play(FadeIn(formula))
        self.wait(0.7)
