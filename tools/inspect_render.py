import argparse
import io
import json
import math
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageStat


@dataclass(frozen=True)
class Clip:
    path: Path
    label: str
    loop: bool = False


@dataclass(frozen=True)
class Snapshot:
    clip: Clip
    time: float
    duration: float
    image: Image.Image


def parse_args() -> argparse.Namespace:
    """Lit les options d'inspection."""
    parser = argparse.ArgumentParser(
        description="Créer une planche compacte de frames clés pour inspecter un rendu."
    )
    parser.add_argument("input", type=Path, help="Vidéo, JSON Manim Slides ou dossier.")
    parser.add_argument("-o", "--output", type=Path, help="Dossier des résultats.")
    parser.add_argument("--tiles", type=int, default=12, help="Images maximum par planche.")
    parser.add_argument("--page", type=int, default=1, help="Page de pauses (à partir de 1).")
    parser.add_argument(
        "--mode",
        choices=("standard", "release"),
        default="standard",
        help="Release : vignettes 800 px et JPEG qualité 95 ; ne modifie pas la vidéo.",
    )
    parser.add_argument(
        "--width", type=int, help="Largeur des vignettes ; 360 px ou 800 en release."
    )
    args = parser.parse_args()
    if args.width is None:
        args.width = 800 if args.mode == "release" else 360
    return args


def slides_from_json(path: Path) -> list[Clip]:
    """Lit l'ordre des clips depuis les métadonnées Manim Slides."""
    data = json.loads(path.read_text(encoding="utf-8"))
    slides = data.get("slides")
    if not isinstance(slides, list):
        raise ValueError(f"Aucune liste 'slides' dans {path}")

    clips: list[Clip] = []
    for index, slide in enumerate(slides, 1):
        file_name = slide.get("file")
        if not isinstance(file_name, str):
            raise ValueError(f"La pause {index} n'a pas de chemin vidéo dans {path}")
        file_path = Path(file_name)
        if not file_path.is_absolute():
            file_path = path.parent.parent / file_path
        clips.append(
            Clip(file_path.resolve(), f"{path.stem} · pause {index}", bool(slide.get("loop")))
        )
    return clips


def find_clips(source: Path) -> tuple[list[Clip], bool]:
    """Retrouve les vidéos rendues sans inclure les caches intermédiaires."""
    if source.is_file():
        if source.suffix.lower() == ".json":
            return slides_from_json(source), True
        if source.suffix.lower() not in {".mp4", ".mov", ".webm", ".mkv"}:
            raise ValueError("Fournir une vidéo, un JSON Manim Slides ou un dossier.")
        return [Clip(source, source.stem)], False

    if not source.is_dir():
        raise ValueError(f"Chemin introuvable : {source}")

    configs = sorted(source.glob("slides/*.json"))
    if not configs:
        configs = sorted(p for p in source.glob("*.json") if p.name != "report.json")
    if configs:
        clips = [clip for path in configs for clip in slides_from_json(path)]
        return clips, True

    videos = sorted(
        path
        for path in source.rglob("*")
        if path.suffix.lower() in {".mp4", ".mov", ".webm", ".mkv"}
        and not {"partial_movie_files", ".inspection", "sections"}.intersection(path.parts)
    )
    return [Clip(path.resolve(), path.stem) for path in videos], False


def run_command(command: list[str]) -> bytes:
    """Exécute FFmpeg et renvoie sa sortie binaire."""
    try:
        result = subprocess.run(command, capture_output=True, check=False)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Outil introuvable : {command[0]}") from exc
    if result.returncode:
        message = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"Échec de {command[0]} : {message[-600:]}")
    return result.stdout


def clip_duration(path: Path) -> float:
    """Renvoie la durée d'une vidéo en secondes."""
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        return 0.0
    raw = run_command(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)]
    )
    duration = float(json.loads(raw)["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(f"Durée vidéo invalide : {path}")
    return duration


def difference_times(path: Path, duration: float) -> list[tuple[float, float]]:
    """Mesure les changements entre images réduites à faible fréquence."""
    fps = min(2.0, 600.0 / duration)
    raw = run_command(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-vf",
            f"fps={fps:.6f},scale=160:90",
            "-pix_fmt",
            "gray",
            "-frames:v",
            "600",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    frame_size = 160 * 90
    count = len(raw) // frame_size
    previous: Image.Image | None = None
    scores: list[tuple[float, float]] = []
    for index in range(count):
        offset = index * frame_size
        frame = Image.frombytes("L", (160, 90), raw[offset : offset + frame_size])
        if previous is not None:
            change = ImageStat.Stat(ImageChops.difference(previous, frame)).mean[0]
            scores.append((min(duration, index / fps), change))
        previous = frame
    return scores


def key_times(path: Path, duration: float, count: int, loop: bool) -> list[float]:
    """Choisit les bornes et les moments de changement visuel importants."""
    if duration <= 0:
        return [0.0]
    end = max(0.0, duration - min(0.15, duration / 2))
    if count == 1:
        return [duration / 2 if loop else end]

    selected = [min(duration * 0.03, 0.2), end]
    min_distance = max(0.15, min(1.0, duration / (count * 2)))
    changes = sorted(difference_times(path, duration), key=lambda pair: pair[1], reverse=True)
    for timestamp, _ in changes:
        if len(selected) >= count:
            break
        if all(abs(timestamp - chosen) > min_distance for chosen in selected):
            selected.append(timestamp)

    for index in range(1, count * 4):
        if len(selected) >= count:
            break
        timestamp = duration * index / (count * 4)
        if all(abs(timestamp - chosen) > min_distance * 0.65 for chosen in selected):
            selected.append(timestamp)
    return sorted(selected)


def get_image(path: Path, timestamp: float, width: int) -> Image.Image:
    """Extrait une vignette, sans charger la vidéo entière en mémoire."""
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        with Image.open(path) as image:
            return image.convert("RGB")
    raw = run_command(
        [
            "ffmpeg",
            "-v",
            "error",
            "-ss",
            f"{timestamp:.3f}",
            "-i",
            str(path),
            "-frames:v",
            "1",
            "-vf",
            f"scale={width}:-2",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ]
    )
    try:
        with Image.open(io.BytesIO(raw)) as image:
            return image.convert("RGB")
    except OSError as exc:
        raise RuntimeError(f"Impossible de lire l'image à {timestamp:.2f}s de {path}") from exc


def allocate_counts(durations: list[float], tiles: int) -> list[int]:
    """Répartit le budget d'images entre les clips de la page."""
    counts = [1] * len(durations)
    while sum(counts) < tiles:
        index = max(range(len(counts)), key=lambda i: durations[i] / counts[i])
        if durations[index] == 0:
            break
        counts[index] += 1
    return counts


def format_time(seconds: float) -> str:
    """Affiche le temps d'une vignette."""
    minutes, remaining = divmod(seconds, 60)
    return f"{int(minutes):02d}:{remaining:04.1f}"


def make_storyboard(
    snapshots: list[Snapshot], output: Path, width: int, *, release: bool = False
) -> None:
    """Assemble toutes les captures dans une seule image JPEG."""
    columns = min(3, len(snapshots))
    rows = math.ceil(len(snapshots) / columns)
    tile_height = round(width * 9 / 16) + 37
    padding = 10
    board = Image.new(
        "RGB",
        (columns * (width + padding) + padding, rows * (tile_height + padding) + padding),
        "#111318",
    )
    draw = ImageDraw.Draw(board)
    font = ImageFont.load_default(size=15)
    for index, snapshot in enumerate(snapshots):
        col, row = index % columns, index // columns
        x = padding + col * (width + padding)
        y = padding + row * (tile_height + padding)
        image = ImageOps.contain(snapshot.image, (width, tile_height - 37))
        board.paste(image, (x + (width - image.width) // 2, y))
        label = f"{snapshot.clip.label} · {format_time(snapshot.time)}"
        draw.text((x + 6, y + tile_height - 29), label[:48], font=font, fill="#f1f3f5")
    board.save(
        output, quality=95 if release else 82, subsampling=0 if release else 2, optimize=True
    )


def main() -> int:
    """Produit une planche et un rapport concis sur les images sélectionnées."""
    args = parse_args()
    if not 1 <= args.tiles <= 36 or args.page < 1 or not 160 <= args.width <= 800:
        print("Utiliser --tiles entre 1 et 36, --page >= 1 et --width entre 160 et 800.")
        return 2

    try:
        clips, from_slides = find_clips(args.input.resolve())
        if not clips:
            raise ValueError("Aucun clip trouvé.")
        for clip in clips:
            if not clip.path.is_file():
                raise ValueError(f"Fichier de slide introuvable : {clip.path}")

        output = (args.output or args.input.resolve().parent / ".inspection").resolve()
        output.mkdir(parents=True, exist_ok=True)
        start = (args.page - 1) * args.tiles
        selected_clips = clips[start : start + args.tiles]
        if not selected_clips:
            raise ValueError(f"Page {args.page} vide : {len(clips)} clip(s) au total.")

        durations = [clip_duration(clip.path) for clip in selected_clips]
        budgets = [1] * len(durations) if from_slides else allocate_counts(durations, args.tiles)
        snapshots: list[Snapshot] = []
        report_entries: list[dict[str, object]] = []
        for clip, duration, budget in zip(selected_clips, durations, budgets, strict=True):
            timestamps = key_times(clip.path, duration, budget, clip.loop)
            for timestamp in timestamps:
                image = get_image(clip.path, timestamp, args.width)
                snapshots.append(Snapshot(clip, timestamp, duration, image))
                report_entries.append(
                    {
                        "clip": clip.label,
                        "file": str(clip.path),
                        "time_s": round(timestamp, 2),
                        "duration_s": round(duration, 2),
                        "loop": clip.loop,
                    }
                )

        suffix = "" if args.page == 1 else f"_page_{args.page:02d}"
        storyboard = output / f"storyboard{suffix}.jpg"
        make_storyboard(snapshots, storyboard, args.width, release=args.mode == "release")
        report = output / f"report{suffix}.json"
        report.write_text(
            json.dumps(
                {
                    "source": str(args.input.resolve()),
                    "manim_slides": from_slides,
                    "page": args.page,
                    "total_clips": len(clips),
                    "frames": report_entries,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        pages = math.ceil(len(clips) / args.tiles)
        print(f"Storyboard : {storyboard}")
        print(f"Rapport : {report}")
        print(f"{len(snapshots)} captures · page {args.page}/{pages}")
        if args.page < pages:
            print(f"Page suivante : --page {args.page + 1}")
        return 0
    except (ValueError, RuntimeError, OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"Inspection impossible : {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
