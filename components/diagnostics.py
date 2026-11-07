import json
from collections.abc import Mapping
from pathlib import Path

from manim import Mobject, Scene, config


def export_layout(scene: Scene, objects: Mapping[str, Mobject], destination: Path) -> None:
    """Exporte les boîtes englobantes et signale les objets hors cadre."""
    half_width = float(config.frame_width) / 2
    half_height = float(config.frame_height) / 2
    entries: list[dict[str, object]] = []

    for name, obj in objects.items():
        left = float(obj.get_left()[0])
        right = float(obj.get_right()[0])
        bottom = float(obj.get_bottom()[1])
        top = float(obj.get_top()[1])
        entries.append(
            {
                "name": name,
                "center": [round(float(value), 3) for value in obj.get_center()[:2]],
                "width": round(float(obj.width), 3),
                "height": round(float(obj.height), 3),
                "out_of_frame": (
                    left < -half_width
                    or right > half_width
                    or bottom < -half_height
                    or top > half_height
                ),
            }
        )

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(
            {
                "scene": type(scene).__name__,
                "frame": {"width": 2 * half_width, "height": 2 * half_height},
                "objects": entries,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
