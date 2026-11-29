"""Discover graph plugins registered by installed Python packages."""

import logging
from importlib.metadata import entry_points
from typing import TypeVar

from graph_api import DataSourcePlugin, Plugin, VisualizerPlugin

DATA_SOURCE_GROUP = "graph_visualizer.data_sources"
VISUALIZER_GROUP = "graph_visualizer.visualizers"

PluginType = TypeVar("PluginType", bound=Plugin)
logger = logging.getLogger(__name__)


def discover_data_source_plugins() -> list[DataSourcePlugin]:
    """Return installed data source plugins available for selection."""
    return _discover_plugins(DATA_SOURCE_GROUP, DataSourcePlugin)


def discover_visualizer_plugins() -> list[VisualizerPlugin]:
    """Return installed visualizer plugins."""
    return _discover_plugins(VISUALIZER_GROUP, VisualizerPlugin)


def _discover_plugins(
    group: str, expected_type: type[PluginType]
) -> list[PluginType]:
    """Instantiate valid registered plugins and log failures individually."""
    plugins: list[PluginType] = []
    for registration in entry_points(group=group):
        try:
            target: object = registration.load()
            if not isinstance(target, type) or not issubclass(target, expected_type):
                raise TypeError(f"Expected a subclass of {expected_type.__name__}.")
            plugins.append(target())
        except Exception:
            logger.warning(
                "Skipping entry point %r in %r (%s).",
                registration.name,
                group,
                registration.value,
                exc_info=True,
            )
    return plugins
