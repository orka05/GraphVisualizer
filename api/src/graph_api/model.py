"""Graph data model shared by the platform and plugins."""

from collections.abc import Mapping
from datetime import date
from typing import TypeAlias

AttributeValue: TypeAlias = int | str | float | date
"""Supported attribute value types. Values keep their original type."""


class Node:
    """A graph node with a unique identifier and typed attributes.

    Args:
        node_id: Identifier that is unique within a graph. Must not be empty.
        attributes: Initial attributes. The mapping is copied, so later
            changes won't affect the node.

    Raises:
        ValueError: If node_id is empty.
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
    """A graph edge connecting two nodes, with typed attributes.

    Whether the edge is directed is defined by the graph that contains it.
    In a directed graph the edge goes from ``source`` to ``target``; in an
    undirected graph the order of the endpoints has no meaning.
    An edge may connect a node to itself.

    Args:
        edge_id: Identifier that is unique within a graph. Must not be empty.
        source: Node where the edge starts.
        target: Node where the edge ends.
        attributes: Initial attributes. The mapping is copied, so later
            changes won't affect the edge.

    Raises:
        ValueError: If edge_id is empty.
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
