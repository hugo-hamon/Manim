import colorsys

import networkx as nx
from helpers import INK, INTERNAL, LINKS, MUTED, PALETTE, footer, label, network
from manim import (
    LEFT,
    Circle,
    Create,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    Rectangle,
    SurroundingRectangle,
    Transform,
    VGroup,
)
from manim_slides import Slide

NODE_TIME = 0.32
FIRST_NODE_TIME = 1.2
GRAPH_SCALE = 0.72
GRAPH_CENTER = [-4.4, 0.25, 0]


def ego(graph: VGroup, links: list[tuple[int, int]], index: int) -> VGroup:
    """Copie le voisinage induit à un saut, avec son nœud central entouré."""
    neighbors = {index} | {b if a == index else a for a, b in links if index in (a, b)}
    nodes = VGroup(*(graph[1][i].copy() for i in sorted(neighbors)))
    edges = VGroup(
        *(
            Line(graph[1][a].get_center(), graph[1][b].get_center(), color=MUTED, stroke_width=2)
            for a, b in links
            if a in neighbors and b in neighbors
        )
    )
    ring = Circle(radius=0.16, color=INK, stroke_width=2).move_to(graph[1][index])
    return VGroup(edges, nodes, ring)


def cluster(graph: VGroup, index: int) -> VGroup:
    """Montre les nœuds d’origine et les arêtes internes d’une communauté."""
    members = range(index * 7, (index + 1) * 7)
    nodes = VGroup(*(graph[1][i].copy() for i in members))
    edges = VGroup(
        *(
            Line(
                graph[1][a].get_center(),
                graph[1][b].get_center(),
                color=PALETTE[index],
                stroke_width=2,
            )
            for a, b in INTERNAL
            if a in members and b in members
        )
    )
    return VGroup(edges, nodes)


def structure_colors(
    count: int, links: list[tuple[int, int]], classes: list[nx.Graph]
) -> list[str]:
    """Attribue une couleur identique aux voisinages enracinés isomorphes."""
    graph = nx.Graph()
    graph.add_nodes_from(range(count))
    graph.add_edges_from(links)
    colors = []
    for index in range(count):
        local = nx.ego_graph(graph, index)
        nx.set_node_attributes(local, {i: i == index for i in local}, "root")
        category = next(
            (
                i
                for i, other in enumerate(classes)
                if nx.is_isomorphic(local, other, node_match=lambda a, b: a["root"] == b["root"])
            ),
            None,
        )
        if category is None:
            category = len(classes)
            classes.append(local)
        rgb = colorsys.hsv_to_rgb((category * 0.618) % 1, 0.55, 0.95)
        colors.append("#" + "".join(f"{round(c * 255):02x}" for c in rgb))
    return colors


def cells(count: int, colors: list[str], center: list[float]) -> VGroup:
    """Une case schématique représente un embedding de nœud, pas un scalaire."""
    group = VGroup(
        *(
            Rectangle(
                width=0.18,
                height=0.46,
                stroke_color=colors[i],
                stroke_width=1,
                fill_color=colors[i],
                fill_opacity=0,
            )
            for i in range(count)
        )
    ).arrange(buff=0.025)
    return group.move_to(center)


def feed_nodes(
    scene: Slide,
    graph: VGroup,
    links: list[tuple[int, int]],
    output: VGroup,
    colors: list[str],
    pause_first: bool = False,
    packets: list[VGroup] | None = None,
) -> None:
    """Fait passer chaque voisinage par le GNN et remplit sa case de sortie."""
    for index, cell in enumerate(output):
        packet = ego(graph, links, index) if packets is None else packets[index].copy()
        packet.set_z_index(1)
        duration = FIRST_NODE_TIME if index == 0 else NODE_TIME
        scene.add(packet)
        scene.play(packet.animate, run_time=duration * 0.6)
        if index == 0 and pause_first:
            scene.next_slide()
        scene.play(
            packet.animate.scale_to_fit_width(1.25).move_to([-1.8, 0.3, 0]), run_time=duration * 0.6
        )
        if index == 0 and pause_first:
            scene.next_slide()
        scene.play(packet.animate.move_to([0, 0.3, 0]), run_time=duration * 0.6)
        token = Dot([0.75, 0.3, 0], radius=0.10, color=colors[index]).set_z_index(1)
        scene.remove(packet)
        scene.add(token)
        scene.play(token.animate.move_to([1.2, 0.3, 0]), run_time=0.2)
        scene.play(
            token.animate.move_to(cell),
            cell.animate.set_fill(opacity=0.9),
            run_time=duration * 0.65,
        )
        scene.remove(token)
        if index == 0 and pause_first:
            scene.next_slide()


def pooling_example(scene: Slide, graph: VGroup | None = None) -> None:
    """Compare les représentations de voisinages fins et de communautés."""
    if graph is None:
        graph = network().scale(0.9).move_to([3.1, 0.15, 0])
        scene.add(graph)
    raw = network().scale(GRAPH_SCALE).move_to(GRAPH_CENTER)
    heading = label("Différence de représentation avant et aprés pooling", 32).move_to(
        [-6.15, 2.9, 0], aligned_edge=LEFT
    )
    frame = footer(2)
    scene.play(Transform(graph, raw), FadeIn(frame), FadeIn(heading), run_time=1.5)
    scene.next_slide()

    box = Rectangle(
        width=1.9, height=2, color=MUTED, fill_color="#111720", fill_opacity=1
    ).set_z_index(3)
    box.move_to([0, 0.3, 0])
    box_title = label("GNN", 26).move_to(box).set_z_index(4)
    hint = label("Voisinage à 1 saut", 19, MUTED).move_to([-4.4, -1.8, 0])
    structure_types: list[nx.Graph] = []
    fine_colors = structure_colors(21, LINKS, structure_types)
    fine = cells(21, fine_colors, [4, 1, 0])
    fine_label = label("21 nœuds", 19).move_to([4, 1.8, 0])
    scene.play(
        FadeIn(box),
        FadeIn(box_title),
        FadeIn(hint),
        FadeIn(fine),
        FadeIn(fine_label),
        run_time=0.7,
    )
    feed_nodes(scene, graph, LINKS, fine, fine_colors, pause_first=True)
    scene.next_slide()

    regions = VGroup()
    for i in range(3):
        community = VGroup(*graph[1][i * 7 : (i + 1) * 7])
        circle = Circle(
            radius=max(community.width, community.height) / 2 + 0.15,
            color=PALETTE[i],
            stroke_width=2,
        ).move_to(community)
        regions.add(DashedVMobject(circle, num_dashes=32))
    for region in sorted(regions, key=lambda r: r.get_center()[0]):
        scene.play(Create(region), run_time=0.7)
    scene.next_slide()
    coarse_target = network(True).scale(GRAPH_SCALE).move_to(GRAPH_CENTER)
    scene.play(Transform(graph, coarse_target), FadeOut(regions), run_time=1.6)
    scene.next_slide()
    # Trois nœuds uniques pour le second passage, malgré les points superposés du morphing.
    coarse_nodes = VGroup(*(graph[1][i * 7].copy() for i in range(3)))
    coarse_links = [(0, 1), (0, 2), (1, 2)]
    coarse = VGroup(
        VGroup(*(Line(coarse_nodes[a], coarse_nodes[b], color=INK) for a, b in coarse_links)),
        coarse_nodes,
    )
    coarse_colors = list(PALETTE)
    reduced = cells(3, coarse_colors, [4, -0.7, 0])
    reduced_label = label("3 communautés", 19).move_to([4, 0.05, 0])
    scene.play(FadeIn(reduced), FadeIn(reduced_label), run_time=0.5)
    feed_nodes(
        scene,
        coarse,
        coarse_links,
        reduced,
        coarse_colors,
        packets=[cluster(raw, i) for i in range(3)],
    )
    scene.next_slide()

    scene.play(
        FadeOut(graph),
        FadeOut(box),
        FadeOut(box_title),
        FadeOut(hint),
        fine.animate.move_to([-3.5, 1.35, 0]),
        reduced.animate.move_to([3.5, 1.35, 0]),
        fine_label.animate.move_to([-3.5, 2.1, 0]),
        reduced_label.animate.move_to([3.5, 2.1, 0]),
        run_time=1,
    )
    fine_ego = ego(raw, LINKS, 0).scale_to_fit_height(1.6).move_to([-3.5, -0.5, 0])
    blue = Dot([2.75, -0.45, 0], radius=0.16, color=PALETTE[0])
    others = VGroup(
        Dot([4.8, 0.25, 0], radius=0.16, color=PALETTE[1]),
        Dot([4.8, -1.15, 0], radius=0.16, color=PALETTE[2]),
    )
    zoom = Circle(
        radius=0.85, color=PALETTE[0], stroke_width=2.5, fill_color=PALETTE[0], fill_opacity=0.06
    ).move_to(blue)
    links = VGroup(
        *(Line(blue, node, buff=0.04, color=MUTED, stroke_width=2) for node in others),
        Line(others[0], others[1], buff=0.04, color=MUTED),
    )
    expanded_links = VGroup(
        *(Line(zoom, node, buff=0.04, color=MUTED, stroke_width=2) for node in others),
        links[2].copy(),
    )
    coarse_ego = VGroup(links, blue, others)
    inside = cluster(raw, 0)
    inside.scale(1.12 / max(inside.width, inside.height)).move_to(blue)
    inside.set_z_index(2)
    captions = VGroup(
        label("Relations entre personnes", 21).move_to([-3.5, -1.85, 0]),
        label("Relations entre communautés", 21).move_to([3.5, -1.85, 0]),
    )
    highlights = VGroup(
        SurroundingRectangle(fine[0], color=INK, buff=0.05),
        SurroundingRectangle(reduced[0], color=INK, buff=0.05),
    )
    scene.play(
        FadeIn(fine_ego),
        FadeIn(coarse_ego),
        FadeIn(captions),
        Create(highlights),
        run_time=0.8,
    )
    scene.play(
        Transform(blue, zoom),
        Transform(links, expanded_links),
        FadeIn(inside, scale=0.15),
        run_time=1.2,
    )
    scene.next_slide()
