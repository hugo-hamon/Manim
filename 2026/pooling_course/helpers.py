from manim import Dot, Line, Rectangle, Text, VGroup, config

BACKGROUND = "#000000"
FOOTER_COLOR = "#D9D9D9"
INK = "#F1F4F8"
MUTED = "#9AA9BA"
PALETTE = ("#58C4DD", "#F4BA65", "#A99BEF")

BRIDGES = [(2, 7), (3, 12), (6, 7), (4, 15), (5, 14), (6, 16), (11, 16), (12, 17)]
COMMUNITY_EDGES = (
    [(i, (i + 1) % 7) for i in range(7)],
    [(6, i) for i in range(6)],
    [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 6), (6, 3)],
)
INTERNAL = [
    (7 * group + a, 7 * group + b) for group, edges in enumerate(COMMUNITY_EDGES) for a, b in edges
]
LINKS = INTERNAL + BRIDGES


def label(value: str, size: float = 24, color: str = INK) -> Text:
    """Applique la typographie du cours."""
    return Text(value, font="DejaVu Sans", font_size=size, color=color)


def footer(page: int) -> VGroup:
    """Construit le bandeau retenu pour toutes les pages du cours."""
    group = VGroup(
        Rectangle(
            width=config.frame_width,
            height=0.4,
            stroke_width=0,
            fill_color=FOOTER_COLOR,
            fill_opacity=1,
        ).move_to([0, -3.675, 0])
    )
    for value, x, y in (
        ("MLG", -6.1, -3.68),
        ("Hugo Hamon", -1.5, -3.70),
        ("18/10/2026", 3.7, -3.68),
        (f"{page:02d}", 6.15, -3.68),
    ):
        group.add(label(value, 18, "#25282D").move_to([x, y, 0]))
    return group


def network(coarse: bool = False) -> VGroup:
    """Illustre des communautés irrégulières avec plusieurs liens intergroupes."""
    centers = [(-1.25, 0.7), (1.25, 0.65), (0, -1.15)]
    offsets = [
        (-0.8, 0.15),
        (-0.35, 0.75),
        (0.45, 0.6),
        (0.9, -0.1),
        (0.4, -0.65),
        (-0.5, -0.55),
        (0.05, 0.05),
    ]
    points = []
    nodes = VGroup()
    for i, (cx, cy) in enumerate(centers):
        for j, (dx, dy) in enumerate(offsets):
            point = [
                cx + (0 if coarse else dx * (1 - i * 0.08)),
                cy + (0 if coarse else dy + (0.12 if j % 2 == i else 0)),
                0,
            ]
            points.append(point)
            nodes.add(Dot(point, radius=0.27 if coarse else 0.095, color=PALETTE[i]))
    edges = VGroup()
    for a, b in INTERNAL:
        edges.add(
            Line(
                points[a],
                points[b],
                color=PALETTE[a // 7],
                stroke_width=1.7,
                stroke_opacity=0 if coarse else 0.45,
            )
        )
    bridges = BRIDGES
    seen = set()
    for a, b in bridges:
        pair = (a // 7, b // 7)
        count = sum((u // 7, v // 7) == pair for u, v in bridges)
        opacity = (0 if pair in seen else 0.85) if coarse else 0.38
        edges.add(
            Line(
                points[a],
                points[b],
                color=INK,
                stroke_width=count * 1.3 if coarse else 1.5,
                stroke_opacity=opacity,
            )
        )
        seen.add(pair)
    return VGroup(edges, nodes)
