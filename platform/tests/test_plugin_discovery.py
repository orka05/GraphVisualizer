import sys
import unittest
from collections.abc import Mapping
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from graph_api import DataSourcePlugin, Graph, PluginParameter, VisualizerPlugin
from graph_platform.plugin_discovery import (
    discover_data_source_plugins,
    discover_visualizer_plugins,
)


class StubDataSource(DataSourcePlugin):
    @property
    def identifier(self) -> str:
        return "stub-source"

    @property
    def name(self) -> str:
        return "Stub source"

    @property
    def parameters(self) -> tuple[PluginParameter, ...]:
        return ()

    def build_graph(self, values: Mapping[str, str]) -> Graph:
        raise AssertionError("Discovery should only instantiate the plugin.")


class StubVisualizer(VisualizerPlugin):
    @property
    def identifier(self) -> str:
        return "stub-visualizer"

    @property
    def name(self) -> str:
        return "Stub visualizer"

    def render(self, graph: Graph) -> str:
        raise AssertionError("Discovery should only instantiate the plugin.")


class BrokenDataSource(StubDataSource):
    def __init__(self) -> None:
        raise RuntimeError("Broken constructor")


class PluginDiscoveryTests(unittest.TestCase):
    def test_returns_empty_lists_when_no_plugins_are_registered(self) -> None:
        with TemporaryDirectory() as directory, patch.object(sys, "path", [directory]):
            self.assertEqual(discover_data_source_plugins(), [])
            self.assertEqual(discover_visualizer_plugins(), [])

    def test_discovers_registered_plugins_in_their_groups(self) -> None:
        with TemporaryDirectory() as directory:
            self._register_plugins(
                Path(directory),
                "[graph_visualizer.data_sources]\n"
                f"source = {__name__}:StubDataSource\n"
                "[graph_visualizer.visualizers]\n"
                f"visualizer = {__name__}:StubVisualizer\n",
            )
            with patch.object(sys, "path", [directory]):
                sources = discover_data_source_plugins()
                visualizers = discover_visualizer_plugins()

        self.assertEqual([type(plugin) for plugin in sources], [StubDataSource])
        self.assertEqual([type(plugin) for plugin in visualizers], [StubVisualizer])

    def test_skips_broken_entry_points_and_discovers_remaining_plugins(self) -> None:
        with TemporaryDirectory() as directory:
            self._register_plugins(
                Path(directory),
                "[graph_visualizer.data_sources]\n"
                f"wrong = {__name__}:StubVisualizer\n"
                f"missing = {__name__}:MissingPlugin\n"
                f"broken = {__name__}:BrokenDataSource\n"
                f"source = {__name__}:StubDataSource\n",
            )
            with patch.object(sys, "path", [directory]):
                with self.assertLogs("graph_platform.plugin_discovery", "WARNING") as logs:
                    sources = discover_data_source_plugins()

        self.assertEqual([type(plugin) for plugin in sources], [StubDataSource])
        self.assertEqual(len(logs.records), 3)
        for record, name in zip(logs.records, ("wrong", "missing", "broken")):
            self.assertIn(f"entry point {name!r}", record.getMessage())
            self.assertIn("graph_visualizer.data_sources", record.getMessage())

    def _register_plugins(self, directory: Path, registrations: str) -> None:
        metadata = directory / "test_plugins-1.0.dist-info"
        metadata.mkdir()
        (metadata / "METADATA").write_text(
            "Name: test-plugins\nVersion: 1.0\n", encoding="utf-8"
        )
        (metadata / "entry_points.txt").write_text(registrations, encoding="utf-8")
