import sys

sys.path.append(".")
sys.path.append("..")
sys.path.append("../..")


from manim_imports_ext import *


class TestComplex(InteractiveScene):
    def construct(self):
        positions = {
            1: [1, 2, 0],
            2: [-0.2, 0.2, 0],
            3: [0.2, -0.2, 0],
            4: [-0.2, -0.2, 0],
        }
        edges_list = [(1, 2), (2, 3), (3, 4), (1, 3), (1, 4)]

        graph = Graph(
            positions,
            edges_list,
            node_radius=0.12,
            node_config=dict(color=WHITE),
            edge_config=dict(stroke_width=3),
        )

        self.play(CreateGraph(graph))
        self.wait()

        self.play(
            graph[1].animate.move_to([1, 1, 0]),
            graph[2].animate.move_to([-1, 1, 0]),
            graph[3].animate.move_to([1, -1, 0]),
            graph[4].animate.move_to([-1, -1, 0]),
            run_time=2,
        )
        self.wait()
