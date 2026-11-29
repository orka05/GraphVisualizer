"""Communication between the platform and plugins."""

from collections.abc import Callable, Mapping
from typing import TypeAlias

from graph_api import DataSourcePlugin, Graph, VisualizerPlugin

GraphOperation: TypeAlias = Callable[[Graph], Graph]
"""Operation that returns a subgraph, such as a search or a filter."""


class GraphService:
    """Connects data source plugins with visualizer plugins.

    Keeps the loaded graph and the current graph, which is the result of all
    operations applied since loading.
    """

    def __init__(self) -> None:
        self._loaded: Graph | None = None
        self._current: Graph | None = None

    @property
    def graph(self) -> Graph:
        """The current graph.

        Raises:
            RuntimeError: If no graph is loaded.
        """
        if self._current is None:
            raise RuntimeError("No graph is loaded.")
        return self._current

    def load(self, source: DataSourcePlugin, values: Mapping[str, str]) -> Graph:
        """Load a graph through a data source plugin and keep it.

        The previous graph is kept if loading fails.

        Raises:
            ValueError: If the plugin cannot build the graph.
        """
        graph = source.load(values)
        self._loaded = graph
        self._current = graph
        return graph

    def apply(self, operation: GraphOperation) -> Graph:
        """Replace the current graph with the result of the operation.

        Raises:
            RuntimeError: If no graph is loaded.
            ValueError: If the operation is not valid for the graph.
        """
        self._current = operation(self.graph)
        return self._current

    def reset(self) -> Graph:
        """Discard all operations and return to the loaded graph.

        Raises:
            RuntimeError: If no graph is loaded.
        """
        if self._loaded is None:
            raise RuntimeError("No graph is loaded.")
        self._current = self._loaded
        return self._loaded

    def render(self, visualizer: VisualizerPlugin) -> str:
        """Return the HTML of the current graph created by the visualizer.

        Raises:
            RuntimeError: If no graph is loaded.
        """
        return visualizer.render(self.graph)