from manim import WHITE, Circle, MathTex, VGroup


def labeled_node(
    label: str,
    *,
    radius: float = 0.48,
    stroke_color: str = "#58C4DD",
) -> VGroup:
    """Crée un sommet de graphe avec une étiquette mathématique centrée."""
    circle = Circle(radius=radius, color=stroke_color, stroke_width=4)
    text = MathTex(label, color=WHITE).scale(0.8).move_to(circle)
    return VGroup(circle, text)
