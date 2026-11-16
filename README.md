# Présentations Manim

Présentations regroupées par année avec des composants et outils partagés.
Lire `AGENTS.md` pour les conventions et le cycle de validation.

## Installation

Python 3.11+, Manim Community, FFmpeg/FFprobe, LaTeX et les dépendances
système recommandées par Manim (voir [l'installation officielle](https://docs.manim.community/en/stable/installation.html)).

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Manim 0.21.0 et Manim Slides 5.7.0 sont épinglés dans `requirements.txt`.
Manim 0.22 a supprimé `write_to_movie`, encore utilisé par cette version de Slides ;
ne pas mettre Manim à jour seul. PySide6 fournit le lecteur de présentation.

## Arborescence

```text
Manim/
├── AGENTS.md, CLAUDE.md, manim.cfg, pyproject.toml
├── components/
│   ├── graphs.py            # exemple de composant graphique réutilisable
│   └── diagnostics.py       # export des coordonnées / tailles
├── tools/
│   ├── render.py            # profils rapides et de validation
│   └── inspect_render.py    # planches de frames clés
└── 2026/
    └── demo_graph/
        ├── README.md
        ├── scene.py
        └── slides.py
```

Pour une nouvelle présentation, créer un dossier sous l'année correspondante et
un `README.md` de quelques lignes. Créer `assets/` et les fichiers nécessaires à
mesure des besoins, sans recopier les utilitaires existants.

## Produire une scène

Depuis la racine `Manim/` :

```bash
python tools/render.py 2026/demo_graph/scene.py TriangleGraph --mode quick
python tools/render.py 2026/demo_graph/scene.py TriangleGraph --mode review
python tools/inspect_render.py 2026/demo_graph/media/videos -o 2026/demo_graph/.inspection
ruff format .
ruff check .
```

- `quick` : 854×480, 15 FPS — aperçu rapide.
- `review` : 1920×1080, 30 FPS — contrôle avant livraison.
- La configuration commune (`manim.cfg`) est explicitement passée au rendu,
  même si les scènes se trouvent dans des sous-dossiers.
- Les sorties de rendu restent dans le dossier de la présentation concernée.

Avec Manim Slides, hériter de `Slide`, insérer `self.next_slide()` aux pauses
pertinentes, installer `manim-slides` et ajouter `--slides` :

```bash
python tools/render.py 2026/ma_presentation/slides.py MaSlide --mode quick --slides
python tools/inspect_render.py 2026/ma_presentation/slides/MaSlide.json
cd 2026/ma_presentation && manim-slides present MaSlide
```

L'inspection d'un fichier JSON Manim Slides respecte l'ordre des diapositives
et montre leur état final (ou un état intermédiaire pour les boucles). Pour
une vidéo `.mp4`, l'outil propose des images de début/fin et des moments de
changement visuel. Il écrit un `storyboard.jpg` et un `report.json` : **ne
montrer à l'agent que le JPEG**, puis ouvrir le JSON si une précision est utile.

Pour plus de 12 pauses, `--page 2` (puis 3, etc.) montre les suivantes ; `--tiles`
permet de changer le nombre d'images par planche.

## Diagnostic géométrique facultatif

Après avoir positionné les objets d'une scène :

```python
from pathlib import Path

from components.diagnostics import export_layout

export_layout(self, {"graph": graph, "equation": equation}, Path(".inspection/layout.json"))
```

Le JSON contient le centre, la largeur, la hauteur et un indicateur de débordement.
Ce diagnostic contrôle un **état précis** de la scène ; il ne remplace pas le rendu.

## Mode release

Pour une vidéo finale en **3840×2160 à 60 FPS**, choisir explicitement :

```bash
python tools/render.py 2026/pooling_course/slides.py PoolingCourse --mode release --slides
```

Le mode quick reste le mode par défaut ; review reste en 1080p/30 FPS.
Le mode release est plus coûteux : réserver ce rendu à la version finale.
Les durées d’animation (dont `LOOP_DURATION`) ne sont pas modifiées.

Pour une planche d’inspection plus détaillée :

```bash
python tools/inspect_render.py 2026/pooling_course/slides/PoolingCourse.json --mode release
```

L’inspection release utilise des vignettes de 800 px et un JPEG qualité 95 sans
sous-échantillonnage chromatique, depuis des captures PNG intermédiaires.
`--width` reste prioritaire. Ce mode ne change ni les FPS ni la qualité du fichier
vidéo source et ne peut pas recréer des détails absents d’un brouillon 480p.
