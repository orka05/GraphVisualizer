"""Graph data model shared by the platform and plugins."""

from collections.abc import Iterable, Mapping
from datetime import date
from typing import TypeAlias

AttributeValue: TypeAlias = int | str | float | date
"""Supported attribute value types. Values keep their original type."""


class Node:
    """A graph node with a unique id and typed attributes.

    The attributes mapping is copied. Raises ValueError if the id is empty.
    """

    def __init__(
        self,
        node_id: str,
        attributes: Mapping[str, AttributeValue] | None = None,
    ) -> None:
        if not node_id:
            raise ValueError("Node id must not be empty.")
        self._id = node_id
        self.attributes: dict[str, AttributeValue] = dict(attributes or {})

    @property
    def id(self) -> str:
        """Identifier of the node. It cannot be changed after creation."""
        return self._id

    def __repr__(self) -> str:
        return f"Node(id={self._id!r}, attributes={self.attributes!r})"

class Edge:
    """An edge from source to target node, with a unique id and typed attributes.

    The containing graph decides whether the edge is directed. The attributes
    mapping is copied. Raises ValueError if the id is empty.
    """

    def __init__(
        self,
        edge_id: str,
        source: Node,
        target: Node,
        attributes: Mapping[str, AttributeValue] | None = None,
    ) -> None:
        if not edge_id:
            raise ValueError("Edge id must not be empty.")
        self._id = edge_id
        self._source = source
        self._target = target
        self.attributes: dict[str, AttributeValue] = dict(attributes or {})

    @property
    def id(self) -> str:
        """Identifier of the edge. It cannot be changed after creation."""
        return self._id

    @property
    def source(self) -> Node:
        """Node where the edge starts. It cannot be changed after creation."""
        return self._source

    @property
    def target(self) -> Node:
        """Node where the edge ends. It cannot be changed after creation."""
        return self._target

    def __repr__(self) -> str:
        return (
            f"Edge(id={self._id!r}, source={self._source.id!r}, "
            f"target={self._target.id!r}, attributes={self.attributes!r})"
        )

class Graph:
    """A directed or undirected graph of nodes and edges.

    Supports connected, disconnected, cyclic, and acyclic graphs, including
    self-loops and isolated nodes.
    """

    def __init__(self, *, directed: bool) -> None:
        self._directed = directed
        self._nodes: dict[str, Node] = {}
        self._edges: dict[str, Edge] = {}
        # Node pairs already connected in an undirected graph.
        self._connected_pairs: set[frozenset[str]] = set()

    @property
    def directed(self) -> bool:
        """Whether the edges go from source to target."""
        return self._directed

    @property
    def nodes(self) -> list[Node]:
        """Nodes in insertion order. Changing the returned list does not
        change the graph."""
        return list(self._nodes.values())

    @property
    def edges(self) -> list[Edge]:
        """Edges in insertion order. Changing the returned list does not
        change the graph."""
        return list(self._edges.values())

    def add_node(self, node: Node) -> None:
        """Add a node to the graph.

        Raises:
            ValueError: If the graph already has a node with the same id.
        """
        if node.id in self._nodes:
            raise ValueError(f"Node with id {node.id!r} already exists.")
        self._nodes[node.id] = node

    def add_edge(self, edge: Edge) -> None:
        """Add an edge between two nodes that are already in the graph.

        In an undirected graph, two nodes can be connected by only one edge,
        because A–B and B–A are the same connection.

        Raises:
            ValueError: If the graph already has an edge with the same id,
                if an endpoint is not a node of this graph, or if the graph
                is undirected and the nodes are already connected.
        """
        if edge.id in self._edges:
            raise ValueError(f"Edge with id {edge.id!r} already exists.")
        for endpoint in (edge.source, edge.target):
            if self._nodes.get(endpoint.id) is not endpoint:
                raise ValueError(
                    f"Node with id {endpoint.id!r} is not part of the graph."
                )
        pair = frozenset((edge.source.id, edge.target.id))
        if not self._directed and pair in self._connected_pairs:
            raise ValueError(
                f"Nodes {edge.source.id!r} and {edge.target.id!r} are already "
                "connected in this undirected graph."
            )
        self._edges[edge.id] = edge
        if not self._directed:
            self._connected_pairs.add(pair)

    def get_node(self, node_id: str) -> Node | None:
        """Return the node with the given id, or None if there is none."""
        return self._nodes.get(node_id)

    def get_edge(self, edge_id: str) -> Edge | None:
        """Return the edge with the given id, or None if there is none."""
        return self._edges.get(edge_id)

    def subgraph(self, node_ids: Iterable[str]) -> "Graph":
        """Return a new graph with the given nodes and the edges between them.

        The new graph keeps the direction of this graph and shares its node
        and edge objects, so attribute changes are visible in both graphs.
        This graph is not changed, so it can always be used again.

        Raises:
            ValueError: If an id is not a node of this graph.
        """
        selected = set(node_ids)
        missing = selected - self._nodes.keys()
        if missing:
            raise ValueError(f"Nodes {sorted(missing)!r} are not part of the graph.")

        result = Graph(directed=self._directed)
        for node in self._nodes.values():
            if node.id in selected:
                result.add_node(node)
        for edge in self._edges.values():
            if edge.source.id in selected and edge.target.id in selected:
                result.add_edge(edge)
        return result

    def __repr__(self) -> str:
        return (
            f"Graph(directed={self._directed!r}, nodes={len(self._nodes)}, "
            f"edges={len(self._edges)})"
        )
