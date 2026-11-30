"""Graph data model shared by the platform and plugins."""

from collections.abc import Iterable, Iterator, Mapping, MutableMapping
from datetime import date
from typing import TypeAlias

AttributeValue: TypeAlias = int | str | float | date
"""Supported attribute value types. Values keep their original type."""

# Exact types, so subclasses such as bool and datetime are rejected.
_ATTRIBUTE_TYPES = (int, str, float, date)


class Attributes(MutableMapping[str, AttributeValue]):
    """Attributes of a node or edge, keyed by name.

    Works like a dict, but every key must be a str and every value an int,
    str, float, or date. Subclasses such as bool and datetime are not allowed.

    Raises:
        TypeError: If a key or value of an unsupported type is added.
    """

    def __init__(self, values: Mapping[str, AttributeValue] | None = None) -> None:
        self._values: dict[str, AttributeValue] = {}
        if values is not None:
            self.update(values)

    def __setitem__(self, key: str, value: AttributeValue) -> None:
        if type(key) is not str:
            raise TypeError(f"Attribute name must be a str, not {type(key).__name__}.")
        if type(value) not in _ATTRIBUTE_TYPES:
            raise TypeError(
                f"Attribute {key!r} has unsupported type {type(value).__name__}; "
                "expected int, str, float, or date."
            )
        self._values[key] = value

    def __getitem__(self, key: str) -> AttributeValue:
        return self._values[key]

    def __delitem__(self, key: str) -> None:
        del self._values[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._values)

    def __len__(self) -> int:
        return len(self._values)

    def __repr__(self) -> str:
        return repr(self._values)


class GraphElement:
    """Common part of nodes and edges: a unique id and typed attributes.

    The attributes mapping is copied. Raises ValueError if the id is empty
    and TypeError if an attribute has an unsupported type.
    """

    def __init__(
        self,
        element_id: str,
        attributes: Mapping[str, AttributeValue] | None = None,
    ) -> None:
        if not element_id:
            raise ValueError(f"{type(self).__name__} id must not be empty.")
        self._id = element_id
        self._attributes = Attributes(attributes)

    @property
    def id(self) -> str:
        """Identifier of the element. It cannot be changed after creation."""
        return self._id

    @property
    def attributes(self) -> Attributes:
        """Attributes of the element. Values are checked when they are added."""
        return self._attributes


class Node(GraphElement):
    """A graph node with a unique id and typed attributes."""

    def __init__(
        self,
        node_id: str,
        attributes: Mapping[str, AttributeValue] | None = None,
    ) -> None:
        super().__init__(node_id, attributes)

    def __repr__(self) -> str:
        return f"Node(id={self._id!r}, attributes={self.attributes!r})"

class Edge(GraphElement):
    """An edge from source to target node, with a unique id and typed attributes.

    The containing graph decides whether the edge is directed.
    """

    def __init__(
        self,
        edge_id: str,
        source: Node,
        target: Node,
        attributes: Mapping[str, AttributeValue] | None = None,
    ) -> None:
        super().__init__(edge_id, attributes)
        self._source = source
        self._target = target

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

    def remove_node(self, node_id: str) -> Node:
        """Remove a node that is not connected to any edge and return it.

        Edges connected to the node, including self-loops, must be removed
        first with remove_edge.

        Raises:
            ValueError: If the graph has no node with the given id, or if the
                node is connected to an edge. The graph is not changed.
        """
        if node_id not in self._nodes:
            raise ValueError(f"Node with id {node_id!r} is not part of the graph.")
        connected = [
            edge.id
            for edge in self._edges.values()
            if node_id in (edge.source.id, edge.target.id)
        ]
        if connected:
            raise ValueError(
                f"Node {node_id!r} is connected to edges {connected!r}. "
                "Remove these edges first."
            )
        return self._nodes.pop(node_id)

    def remove_edge(self, edge_id: str) -> Edge:
        """Remove the edge with the given id and return it.

        Its nodes stay in the graph. In an undirected graph, they can be
        connected again by a new edge.

        Raises:
            ValueError: If the graph has no edge with the given id.
        """
        edge = self._edges.pop(edge_id, None)
        if edge is None:
            raise ValueError(f"Edge with id {edge_id!r} is not part of the graph.")
        if not self._directed:
            self._connected_pairs.discard(frozenset((edge.source.id, edge.target.id)))
        return edge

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
