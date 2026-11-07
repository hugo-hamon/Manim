# Instructions pour les agents — présentations Manim

Ce dépôt contient des présentations scientifiques indépendantes, classées par année.
La priorité est la **clarté pédagogique**, puis la **qualité visuelle**, puis la simplicité
du code et la rapidité d'itération. Ces règles s'appliquent à Codex et Claude Code.

## 1. Avant de coder

1. Lire le `README.md` du projet concerné, puis les composants de `components/` déjà disponibles.
2. Comprendre l'idée à communiquer, le public, la durée visée et le mode de diffusion :
   vidéo Manim ou présentation interactive Manim Slides.
3. Découper le contenu en étapes visuelles. Une animation doit expliquer une idée ;
   ne pas transformer chaque phrase en une diapositive textuelle.
4. Modifier le minimum nécessaire. Préserver les autres présentations et les composants existants.
5. Avant d'ajouter un paquet ou une API récente, vérifier la documentation de la version installée.

## 2. Structure du dépôt

```text
Manim/
├── AGENTS.md                  # règles communes
├── CLAUDE.md                  # import des mêmes règles pour Claude Code
├── manim.cfg                  # fond noir et rendu par défaut
├── pyproject.toml             # Ruff
├── components/                # composants réutilisables entre projets
├── tools/                     # rendu et inspection
└── 2026/
    └── nom_presentation/
        ├── README.md          # intention, public et commande de rendu
        ├── scene.py           # scène(s) Manim Community
        ├── slides.py          # uniquement si Manim Slides est utilisé
        └── assets/            # images, SVG, données propres au projet
```

- Ajouter les nouvelles présentations dans `<année>/<nom_en_snake_case>/`.
- Les fichiers `scene.py`, `slides.py` et `assets/` sont créés seulement si nécessaires.
- Mettre les fonctions locales dans `helpers.py` du projet lorsque leur réemploi est incertain.
- Extraire dans `components/` les fonctions réellement réutilisables au sein de plusieurs
  scènes ou projets. Chercher avant de créer et **réutiliser avant de dupliquer**.
- Un composant doit avoir une API courte, des paramètres explicites, des valeurs par défaut
  cohérentes et ne pas dépendre d'un projet particulier.
- Ne pas créer de framework abstrait ou de classe générique pour un besoin ponctuel.

## 3. Python et qualité du code

- Noms de variables et fonctions explicites en `snake_case`, classes en `PascalCase`.
- Fonctions courtes et ciblées ; extraire seulement si cela réduit réellement la complexité.
- **Type hints** sur les arguments et les valeurs de retour des fonctions, y compris
  `construct(self) -> None`. Utiliser les types Manim lorsque cela reste lisible.
- **Docstrings brèves** (une phrase le plus souvent), pour expliquer l'intention ou un
  contrat non évident. Pas de docstring répétant simplement le nom de la fonction.
- **Pas d'en-tête de commentaire ni de docstring de module** : le nom du fichier suffit.
  Les commentaires internes sont réservés aux décisions non évidentes.
- Ne pas utiliser `from manim import *` dans le code du dépôt : imports explicites.
- Éviter le code mort, les paramètres inutilisés et les constantes magiques dispersées.
- Ne pas masquer les erreurs de rendu ou d'import avec un `try/except` général.
- Exécuter `ruff format .` et `ruff check .` après les modifications Python.
- Ne pas formatter/restructurer les fichiers sans rapport avec la demande.

## 4. Direction artistique

- S'inspirer de l'approche de **3Blue1Brown** : fond noir, géométrie nette,
  couleurs d'accent peu nombreuses, mouvement porteur de sens, continuité des objets.
- Privilégier **une idée visuelle par étape**. Éviter les titres systématiques,
  paragraphes, légendes redondantes et effets décoratifs sans utilité.
- Montrer les relations par position, couleur, transformation et mouvement.
- Garder des marges confortables, un contraste fort et des éléments assez grands
  pour un écran de projection. Pas de chevauchement ni d'objets hors cadre.
- Favoriser `Transform`, `ReplacementTransform`, `TransformMatchingTex` et les
  animations progressives lorsque cela préserve l'identité d'un objet.
- Regrouper les animations simultanées qui décrivent une seule action ; utiliser
  des durées et fonctions d'interpolation cohérentes, sans suranimer.
- Utiliser `MathTex` pour les expressions mathématiques, `Tex` pour une phrase ou
  un label dont la typographie LaTeX est souhaitée. `Text` reste adapté pour du
  texte non mathématique ou quand LaTeX complique inutilement le rendu.
- Vérifier les expressions LaTeX et leur lisibilité dans le rendu final.

## 5. Manim Community et Manim Slides

- Une vidéo classique hérite de `Scene` / `ThreeDScene`.
- Une présentation contrôlée au clavier hérite de `Slide` / `ThreeDSlide`.
- Dans Manim Slides, placer `self.next_slide()` **après** une étape visuelle
  achevée, à un endroit où l'orateur peut réellement s'arrêter et parler.
- Chaque segment doit contenir au moins une animation. `self.wait()` n'est pas
  l'équivalent d'une pause interactive ; éviter les appels `next_slide()` vides.
- Employer `self.next_slide(loop=True)` uniquement pour une animation qui peut
  boucler sans saut visuel. Vérifier l'entrée et la sortie de chaque boucle.
- Ne pas introduire de passage automatique (`auto_next`) sans demande explicite.
- Vérifier aussi la présentation **au clavier**, pas seulement la vidéo rendue :
  séquence, transitions, boucles, lisibilité aux points de pause.
- Dans les deux modes, conserver la possibilité de réexécuter une seule scène.

## 6. Cycle de travail et coût des rendus

1. **Code** : construire une scène ou un petit groupe d'animations cohérent.
2. **Brouillon rapide** : `python tools/render.py <fichier.py> <Classe> --mode quick`.
   Profil 854×480 à 15 FPS pour déceler les erreurs rapidement.
3. **Inspection** : `python tools/inspect_render.py <video.mp4>` ; ouvrir uniquement
   le `storyboard.jpg` créé et lire le `report.json` si nécessaire.
4. **Correction ciblée** : ajuster les positions, tailles, couleurs, durées ou pauses.
   Ne pas rerendre toutes les scènes si une seule a changé.
5. **Validation** : `python tools/render.py <fichier.py> <Classe> --mode review`
   pour 1920×1080 à 30 FPS ; visionner la vidéo entière si la fluidité compte.
6. **Slides** : ajouter `--slides` à la commande de rendu, puis examiner
   `slides/<Classe>.json` avec `inspect_render.py` (une image par pause, dans l'ordre).

Le storyboard sélectionne les moments d'activité visuelle dans une vidéo ordinaire,
ou le dernier état de chaque segment pour Manim Slides. Il économise le contexte,
mais **ne remplace pas** une lecture vidéo pour juger précisément des timings.
Utiliser `components.diagnostics.export_layout` pour générer, si utile, un JSON
des positions et tailles des objets nommés. Cela complète les images sans détecter
tous les problèmes de superposition.

Ne pas lancer de rendu 4K ou 60 FPS par défaut. Ne pas supprimer le cache Manim
pour accélérer un test : il sert justement à réutiliser les animations inchangées.
Les dossiers `media/`, `slides/` et `.inspection/` sont des sorties générées.

## 7. Vérifications avant livraison

- Le code modifié passe `ruff format --check` et `ruff check`.
- La scène concernée se rend sans erreur et le storyboard a été **réellement inspecté**.
- Texte lisible, marges suffisantes, contrastes corrects, pas d'élément hors cadre.
- Les animations importantes ont un début, une fin et un temps d'observation pertinents.
- En mode Slides, les pauses sont aux bons endroits et ne coupent pas une animation.
- Si un composant partagé change, vérifier au moins une scène qui l'utilise déjà.
- Mettre à jour le `README.md` du projet si son usage ou ses commandes ont changé.
- Résumer en fin de tâche : fichiers modifiés, rendus vérifiés et limites éventuelles.

## 8. Quand demander une précision

Demander seulement si la réponse modifie réellement le fond ou l'expérience :
public visé, notion à démontrer, interactions souhaitées, nombre approximatif
d'étapes ou format de livraison. Pour les détails mineurs, choisir une solution
simple et expliquer brièvement le choix.
