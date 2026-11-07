from helpers import MUTED, footer, label, network
from manim import LEFT, RIGHT, Arrow, FadeIn, Transform
from manim_slides import Slide


def pooling_example(scene: Slide) -> None:
    """Compare le réseau initial et ses communautés."""
    frame = footer(2)
    heading = label("Voir les relations entre communautés", 34)
    heading.move_to([-6.15, 2.65, 0], aligned_edge=LEFT)
    raw = network().scale(0.85).move_to([-3.6, 0, 0])
    small = network().scale(0.85).move_to([3.5, 0, 0])
    grouped = network(True).scale(0.85).move_to(small)
    left_label = label("21 personnes", 22, MUTED).move_to([-3.6, -2.35, 0])
    right_label = label("3 communautés", 22, MUTED).move_to([3.5, -2.35, 0])
    arrow = Arrow(0.7 * LEFT, 0.7 * RIGHT, color=MUTED, buff=0.05)
    caption = label("Qui est relié à qui, à l’échelle des groupes ?", 23)
    caption.move_to([0, -2.95, 0])
    scene.play(FadeIn(frame), FadeIn(heading), FadeIn(raw), FadeIn(left_label), run_time=0.8)
    scene.next_slide()
    scene.play(FadeIn(small), FadeIn(arrow), run_time=0.6)
    scene.play(Transform(small, grouped), run_time=2)
    scene.play(FadeIn(right_label), FadeIn(caption), run_time=0.5)
    scene.wait(0.4, frozen_frame=False)
    scene.next_slide()
