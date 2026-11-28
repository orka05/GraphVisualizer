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
