# Graphe triangulaire

Démo introductive des sommets et arêtes d’un graphe, pour un public débutant.
La vidéo montre un triangle puis la relation |V| = 3, |E| = 3.
La version interactive comporte deux pauses.

Depuis la racine du dépôt, activer l’environnement :

```bash
source .venv/bin/activate
python tools/render.py 2026/demo_graph/scene.py TriangleGraph --mode quick
python tools/render.py 2026/demo_graph/slides.py TriangleSlides --mode quick --slides
python tools/inspect_render.py 2026/demo_graph/slides/TriangleSlides.json
```

Pour présenter au clavier : `cd 2026/demo_graph && manim-slides present TriangleSlides`.
