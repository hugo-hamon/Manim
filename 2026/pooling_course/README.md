# Pooling sur graphes

La présentation retenue conserve le footer #F3FCF0 personnalisé par Hugo.
Une seule scène, `PoolingCourse`, assemble les chapitres :

- `slides.py` : point d’entrée et ordre du cours.
- `chapters/introduction.py` : titre et attente animée.
- `chapters/pooling_example.py` : comparaison réseau / communautés, conservée.
- `helpers.py` : couleurs, footer, typographie et graphe propres à ce cours.
- `../../components/floating.py` : animation réutilisable `FloatingGraph`.

## Régler le flottement

Modifier `FLOAT_AMPLITUDE = 0.10` en tête de `chapters/introduction.py`.
Il s’agit d’une borne du déplacement euclidien dû au flottement, en unités Manim
(après placement et mise à l’échelle du graphe). La largeur de la scène vaut environ
14.22 unités : 0.10 représente au plus 13.5 pixels en 1920×1080.

- `0` : aucun flottement, le regroupement reste animé.
- `0.05` : moitié du mouvement actuel.
- `0.10` : mouvement discret retenu.
- `0.20` : double du mouvement actuel.

La graine reste fixe : changer l’amplitude conserve exactement les trajectoires.
Le déplacement vers les communautés est indépendant et n’est pas réduit par ce réglage.
Relancer le rendu après modification ; le paramètre fait partie de l’objet animation.
`LOOP_DURATION` règle la durée de lecture (16 secondes par défaut).

## Rendu et présentation

```bash
source .venv/bin/activate
python tools/render.py 2026/pooling_course/slides.py PoolingCourse --mode quick --slides
python tools/render.py 2026/pooling_course/slides.py PoolingCourse --mode review --slides
python tools/inspect_render.py 2026/pooling_course/slides/PoolingCourse.json -o 2026/pooling_course/.inspection/PoolingCourse
manim-slides present --full-screen --hide-info-window --folder 2026/pooling_course/slides PoolingCourse
python -m unittest discover -s tests
```

Flèche droite : sortir de la boucle puis révéler les communautés ; gauche : revenir.
Le format est 16:9. Le plan et les références restent dans `doc/`.
