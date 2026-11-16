import argparse
import os
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    """Lit les paramètres du rendu."""
    parser = argparse.ArgumentParser(description="Rendre une scène Manim avec un profil stable.")
    parser.add_argument("source", type=Path, help="Fichier Python contenant la scène.")
    parser.add_argument("scene", help="Nom de la classe Scene ou Slide.")
    parser.add_argument("--mode", choices=("quick", "review", "release"), default="quick")
    parser.add_argument("--slides", action="store_true", help="Utiliser Manim Slides.")
    return parser.parse_args()


def main() -> int:
    """Lance le moteur de rendu depuis le dossier du projet."""
    args = parse_args()
    root = Path(__file__).resolve().parents[1]
    source = args.source.resolve()
    if not source.is_file() or source.suffix != ".py":
        print(f"Fichier Python introuvable : {source}", file=sys.stderr)
        return 2

    command = ["manim-slides", "render"] if args.slides else ["manim"]
    command += ["--config_file", str(root / "manim.cfg")]
    command += ["--media_dir", str(source.parent / "media")]
    profiles = {
        "quick": ["-ql"],
        "review": ["-r", "1920,1080", "--fps", "30"],
        "release": ["-r", "3840,2160", "--fps", "120"],
    }
    command += profiles[args.mode]
    command += [source.name, args.scene]

    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(root), env.get("PYTHONPATH"))))
    print("Commande :", " ".join(command), flush=True)
    try:
        result = subprocess.run(command, cwd=source.parent, env=env, check=False)
    except FileNotFoundError:
        program = command[0]
        print(f"Commande '{program}' introuvable. Vérifier l'installation.", file=sys.stderr)
        return 127
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
