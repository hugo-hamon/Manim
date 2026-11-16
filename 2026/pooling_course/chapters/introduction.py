from helpers import LINKS, MUTED, footer, label, network
from manim import LEFT, FadeOut, VGroup, smooth
from manim_slides import Slide

from components.floating import FloatingGraph

FLOAT_AMPLITUDE = 0.10
LOOP_DURATION = 16


def pooling_progress(alpha: float) -> float:
    """Conserve les pauses et les transitions indépendamment du flottement."""
    time = alpha * 16
    if time < 7:
        return float(smooth((time - 3) / 4))
    if time < 10:
        return 1.0
    return float(1 - smooth((time - 10) / 4))


def introduction(scene: Slide) -> VGroup:
    """Affiche une attente bouclée puis transmet le graphe au chapitre suivant."""
    title = label("Pooling\nsur graphes", 56).move_to([-6.15, 0.8, 0], aligned_edge=LEFT)
    subtitle = label("Machine Learning on Graphs", 23, MUTED)
    subtitle.move_to([-6.12, -1.15, 0], aligned_edge=LEFT)
    graph = network().scale(0.9).move_to([3.1, 0.15, 0])
    target = network(True).scale(0.9).move_to(graph)
    page = VGroup(footer(1), title, subtitle)
    scene.add(page, graph)
    scene.next_slide(loop=True)
    scene.play(
        FloatingGraph(
            graph,
            LINKS,
            amplitude=FLOAT_AMPLITUDE,
            target=target,
            blend=pooling_progress,
            representatives=[(i // 7) * 7 for i in range(21)],
            run_time=LOOP_DURATION,
        )
    )
    scene.next_slide()
    scene.play(FadeOut(page), run_time=0.5)
    return graph
