from chapters.introduction import introduction
from chapters.pooling_example import pooling_example
from helpers import BACKGROUND
from manim import ManimColor
from manim_slides import Slide


class PoolingCourse(Slide):
    def construct(self) -> None:
        """Assemble les chapitres du cours dans leur ordre de présentation."""
        self.camera.background_color = ManimColor(BACKGROUND)
        graph = introduction(self)
        pooling_example(self, graph)


class PoolingExample(Slide):
    def construct(self) -> None:
        """Rend uniquement le chapitre en cours de travail."""
        self.camera.background_color = ManimColor(BACKGROUND)
        pooling_example(self)
