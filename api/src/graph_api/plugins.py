"""Contracts implemented by data source and visualizer plugins."""

import json
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

from graph_api.model import Edge, Graph, Node


class Plugin(ABC):
    """Common base of all plugins."""

    @property
    @abstractmethod
    def identifier(self) -> str:
        """Unique, stable identifier of the plugin, e.g. "simple-visualizer"."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Name of the plugin shown to the user."""


@dataclass(frozen=True)
class PluginParameter:
    """An input parameter that a data source plugin requires from the user."""

    name: str
    label: str
    description: str = ""


class DataSourcePlugin(Plugin):
    """Parses a data source and builds a graph from it.

    Subclasses define "parameters" and "build_graph". The platform calls "load".
    """

    @property
    @abstractmethod
    def parameters(self) -> Sequence[PluginParameter]:
        """Parameters the user has to enter, e.g. a file path."""

    def load(self, values: Mapping[str, str]) -> Graph:
        """Check that all parameters are given and build the graph.

        Raises:
            ValueError: If a parameter is missing or empty, or if the data
                source cannot be parsed.
        """
        missing = [
            parameter.name
            for parameter in self.parameters
            if not values.get(parameter.name, "").strip()
        ]
        if missing:
            raise ValueError(f"Missing parameters: {', '.join(missing)}.")
        return self.build_graph(values)

    @abstractmethod
    def build_graph(self, values: Mapping[str, str]) -> Graph:
        """Parse the data source and return the graph.

        Attribute values must keep their real type (int, str, float or date).

        Raises:
            ValueError: If the data source cannot be read or parsed.
        """


class VisualizerPlugin(Plugin):
    """Turns a graph into an HTML string that the platform puts on the page.

    Subclass this class for full control over the appearance and behavior of
    the graph. The HTML may contain its own styles and scripts. Every element
    that represents a node must have a "data-node-id" attribute, so that the
    platform can select the same node in all views.

    For simple graphs, subclass NodeVisualizerPlugin instead.
    """

    @abstractmethod
    def render(self, graph: Graph) -> str:
        """Return the HTML representation of the graph."""


@dataclass(frozen=True)
class VisualizerConfig:
    """Settings of the layout and behavior provided by the platform."""

    link_distance: int = 150
    repulsion: int = 300
    draggable: bool = True
    zoomable: bool = True


class NodeVisualizerPlugin(VisualizerPlugin):
    """Visualizer that only describes how a single node looks.

    The platform handles layout, edges and interaction. Subclasses must define
    "render_node" and may override "config" and "edge_label".
    """

    @property
    def config(self) -> VisualizerConfig:
        """Layout and behavior settings."""
        return VisualizerConfig()

    @abstractmethod
    def render_node(self, node: Node) -> str:
        """Return the SVG markup of one node, centered at (0, 0).

        Attribute values inserted into the markup must be escaped, for example
        with html.escape.
        """

    def edge_label(self, edge: Edge) -> str:
        """Return the text shown on an edge. Empty by default."""
        return ""

    def render(self, graph: Graph) -> str:
        """Return a container with the graph data read by the platform."""
        data = {
            "directed": graph.directed,
            "config": asdict(self.config),
            "nodes": [
                {
                    "id": node.id,
                    "markup": self.render_node(node),
                    "attributes": {
                        key: str(value) for key, value in node.attributes.items()
                    },
                }
                for node in graph.nodes
            ],
            "edges": [
                {
                    "id": edge.id,
                    "source": edge.source.id,
                    "target": edge.target.id,
                    "label": self.edge_label(edge),
                }
                for edge in graph.edges
            ],
        }
        # "<" is escaped so that the data cannot close the script element.
        payload = json.dumps(data).replace("<", "\\u003c")
        return (
            '<div class="graph-view">'
            f'<script type="application/json" class="graph-data">{payload}</script>'
            "</div>"
        )