# Références et rôle dans le cours

- Li, Han, Wu, 2018 — [Deeper Insights into Graph Convolutional Networks](https://arxiv.org/abs/1801.07606) : lissage et profondeur des GCN ; ne pas généraliser sans conditions à tous les GNN.
- Alon, Yahav, ICLR 2021 — [On the Bottleneck of Graph Neural Networks](https://arxiv.org/abs/2006.05205) : oversquashing, signaux distants, distinction avec under-reaching.
- Topping et al., ICLR 2022 — [Understanding Over-Squashing and Bottlenecks on Graphs via Curvature](https://arxiv.org/abs/2111.14522) : rôle de la topologie ; traite du rewiring, pas d’une garantie universelle sur le pooling.
- Ying et al., NeurIPS 2018 — [DiffPool](https://arxiv.org/abs/1806.08804) : hiérarchie apprise et affectations souples. Ne garantit pas des groupes chimiquement interprétables.
- Gao, Ji, ICML 2019 — [Graph U-Nets](https://proceedings.mlr.press/v97/gao19a) : sélection gPool par scores ; distinguer l’opérateur de sélection de l’architecture complète et de ses adaptations de connectivité.
- Bianchi, Grattarola, Alippi, ICML 2020 — [MinCutPool](https://proceedings.mlr.press/v119/bianchi20a.html) : affectation souple avec objectif de coupe et régularisation.
- Stanovic, Gaüzère, Brun, 2022 — [Maximal Independent Vertex Set applied to Graph Pooling](https://arxiv.org/abs/2208.01648) : survivants MIVS et affectation des autres nœuds ; ne pas confondre contribution de chaque sommet et conservation sans perte.

Les recommandations pédagogiques et le minutage sont des propositions pour ce public,
non des conclusions tirées de ces articles. Les bénéfices possibles du pooling face
aux trois difficultés sont des motivations conditionnelles, pas un théorème général.
L’expressivité et G2N2 ne sont pas abordés dans ce cours.
