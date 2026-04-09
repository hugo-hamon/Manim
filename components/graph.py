from manim_imports_ext import *

DEFAULT_NODE_RADIUS = 0.12
DEFAULT_EDGE_WIDTH = 3


class CreateGraph(AnimationGroup):
    """
    Animate the appearance of a Graph: nodes fade in first, then edges
    are drawn progressively via ShowCreation.

    Parameters
    ----------
    nodes_first    : if True (default), nodes appear before edges
    edge_lag_ratio : stagger between each edge being drawn (0–1)
    edge_run_time  : total duration of the edge animation
    node_run_time  : duration of the node FadeIn
    """

    def __init__(
        self,
        graph,
        nodes_first=True,
        edge_lag_ratio=0.15,
        edge_run_time=2.0,
        node_run_time=0.8,
        **kwargs,
    ):
        self.graph = graph
        nodes_anim = FadeIn(graph.nodes, run_time=node_run_time)
        edges_anim = LaggedStart(
            *(ShowCreation(e) for e in graph.edges),
            lag_ratio=edge_lag_ratio,
            run_time=edge_run_time,
        )
        anims = (nodes_anim, edges_anim) if nodes_first else (edges_anim, nodes_anim)
        # AnimationGroup calls begin() on all sub-animations upfront so that
        # ShowCreation initialises each edge to zero length (invisible) before
        # the animation starts. lag_ratio=1.0 sequences them back-to-back.
        super().__init__(*anims, lag_ratio=1.0, group=graph, **kwargs)

    def begin(self):
        # Suspend edge updaters before ShowCreation.begin() sets edges to
        # zero length; otherwise updaters would immediately redraw them full.
        self.graph.edges.suspend_updating()
        super().begin()

    def finish(self):
        super().finish()
        self.graph.edges.resume_updating()


class Graph(VGroup):
    """
    Graph with nodes (Dot) and edges (Line) connected by updaters.

    Edges automatically follow node movement.
    Access nodes via graph[node_id].

    Parameters
    ----------
    vertices_pos : dict  {id: [x, y, z]}
    edges_list   : list  [(id1, id2), ...]
    node_radius  : float node radius (default 0.12)
    node_config  : dict  extra kwargs forwarded to Dot(...)
    edge_config  : dict  kwargs forwarded to Line(...)
    """

    def __init__(
        self,
        vertices_pos,
        edges_list,
        node_radius=DEFAULT_NODE_RADIUS,
        node_config=None,
        edge_config=None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        node_config = node_config or {}
        edge_config = edge_config or {}
        self.node_radius = node_radius
        self.vertices_dict = {}
        self.nodes = VGroup()
        self.edges = VGroup()

        for v_id, pos in vertices_pos.items():
            dot = Dot(pos, radius=node_radius, **node_config)
            self.vertices_dict[v_id] = dot
            self.nodes.add(dot)

        for u, v in edges_list:
            edge = Line(
                self.vertices_dict[u].get_center(),
                self.vertices_dict[v].get_center(),
                buff=node_radius,
                **edge_config,
            )

            def update_edge(e, u=u, v=v):
                e.set_points_by_ends(
                    self.vertices_dict[u].get_center(),
                    self.vertices_dict[v].get_center(),
                    buff=self.node_radius,
                )

            edge.add_updater(update_edge)
            self.edges.add(edge)

        # Edges added first so they render behind nodes
        self.add(self.edges, self.nodes)

    def __getitem__(self, item):
        return self.vertices_dict[item]
