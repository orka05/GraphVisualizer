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
