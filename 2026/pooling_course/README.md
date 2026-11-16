# Pooling sur graphes

La présentation conserve le footer personnalisé dans `helpers.py`.
`PoolingCourse` assemble les chapitres ; `PoolingExample` rend seulement le deuxième chapitre :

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
`LOOP_DURATION` règle la durée de lecture (1 seconde actuellement pour les brouillons).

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

## Itération sur l’exemple de pooling

```bash
python tools/render.py 2026/pooling_course/slides.py PoolingExample --mode quick --slides
manim-slides present --folder 2026/pooling_course/slides PoolingExample
```

`LOOP_DURATION = 1` reste inchangé pour les brouillons. `NODE_TIME` et
`FIRST_NODE_TIME` dans `chapters/pooling_example.py` règlent le passage des
voisinages ; le premier est volontairement plus lent et suivi d’une pause.

Le même objet graphe passe de l’introduction au chapitre suivant. Les pauses
montrent : le graphe développé, le premier résultat, les 21 résultats, les cercles,
les communautés contractées, les 3 résultats, puis les deux échelles côte à côte.
Les paquets transportés sont des copies des voisinages induits à un saut, avec
un anneau sur la racine : le graphe de référence reste visible.

Une case symbolise un embedding complet de nœud : les sorties correspondent à
21 × d puis 3 × d, pas à deux embeddings de graphe de dimensions 21 et 3.
Les couleurs codent des classes de voisinages enracinés isomorphes (topologie non
pondérée, sans attributs). Elles sont illustratives, pas calculées par un GNN :
un MPNN à une couche ne distingue pas nécessairement toutes ces classes.
Les communautés ont trois structures internes distinctes : cycle, étoile et deux
triangles reliés par un nœud. Les couleurs des trois cases regroupées représentent
ces contenus agrégés ; elles ne découlent pas de la seule topologie triangulaire du
graphe réduit. Pendant leur passage, la structure interne du cluster est montrée
comme illustration du contenu représenté par le super-nœud. Ce n’est pas une
simulation numérique d’un GNN ou d’une conservation sans perte par le pooling.
Le bloc GNN opaque masque les paquets à l’entrée ; un cercle émerge à droite.
La comparaison finale conserve les trois super-nœuds et leurs liens ; le nœud bleu
s’agrandit pour révéler son cluster d’origine à l’intérieur, comme une vue en zoom.
