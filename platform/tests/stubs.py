"""Stub plugins used to test the communication with the platform."""

from collections.abc import Mapping, Sequence

from graph_api import (
    DataSourcePlugin,
    Edge,
    Graph,
    Node,
    PluginParameter,
    VisualizerPlugin,
)


class StubDataSource(DataSourcePlugin):
    """Returns a fixed graph and remembers the received values."""

    def __init__(self) -> None:
        self.received: list[dict[str, str]] = []

    @property
    def identifier(self) -> str:
        return "stub-data-source"

    @property
    def name(self) -> str:
        return "Stub data source"

    @property
    def parameters(self) -> Sequence[PluginParameter]:
        return (PluginParameter(name="path", label="Path"),)

    def build_graph(self, values: Mapping[str, str]) -> Graph:
        self.received.append(dict(values))
        graph = Graph(directed=True)
        first = Node("1", {"name": "Alice", "age": 25})
        second = Node("2", {"name": "Bob", "age": 40})
        graph.add_node(first)
        graph.add_node(second)
        graph.add_edge(Edge("e1", first, second))
        return graph


class StubVisualizer(VisualizerPlugin):
    """Remembers the received graphs and returns their node ids."""

    def __init__(self) -> None:
        self.received: list[Graph] = []

    @property
    def identifier(self) -> str:
        return "stub-visualizer"

    @property
    def name(self) -> str:
        return "Stub visualizer"

    def render(self, graph: Graph) -> str:
        self.received.append(graph)
        ids = ",".join(node.id for node in graph.nodes)
        return f"<div>{ids}</div>"