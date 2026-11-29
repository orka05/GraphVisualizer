"""Tests of the communication between the platform and plugins."""

import unittest

from graph_api import Graph
from graph_platform.filtering import filter_graph
from graph_platform.search import search_graph
from graph_platform.service import GraphService
from stubs import StubDataSource, StubVisualizer


def keep_first_node(graph: Graph) -> Graph:
    """Stands in for a search or a filter."""
    return graph.subgraph(["1"])


class GraphServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = GraphService()
        self.source = StubDataSource()
        self.visualizer = StubVisualizer()

    def test_load_passes_values_to_data_source(self) -> None:
        graph = self.service.load(self.source, {"path": "data.json"})

        self.assertEqual(self.source.received, [{"path": "data.json"}])
        self.assertIs(self.service.graph, graph)

    def test_visualizer_receives_loaded_graph_and_returns_html(self) -> None:
        graph = self.service.load(self.source, {"path": "data.json"})

        html = self.service.render(self.visualizer)

        self.assertEqual(self.visualizer.received, [graph])
        self.assertEqual(html, "<div>1,2</div>")

    def test_visualizer_receives_result_of_operation(self) -> None:
        self.service.load(self.source, {"path": "data.json"})

        self.service.apply(keep_first_node)

        self.assertEqual(self.service.render(self.visualizer), "<div>1</div>")

    def test_visualizer_receives_search_result(self) -> None:
        self.service.load(self.source, {"path": "data.json"})

        self.service.apply(lambda graph: search_graph(graph, "alice"))

        self.assertEqual(self.service.render(self.visualizer), "<div>1</div>")

    def test_visualizer_receives_filter_result(self) -> None:
        self.service.load(self.source, {"path": "data.json"})

        self.service.apply(lambda graph: filter_graph(graph, "age > 30"))

        self.assertEqual(self.service.render(self.visualizer), "<div>2</div>")

    def test_search_and_filter_can_be_applied_successively(self) -> None:
        self.service.load(self.source, {"path": "data.json"})

        self.service.apply(lambda graph: search_graph(graph, "alice"))
        self.service.apply(lambda graph: filter_graph(graph, "age > 30"))

        self.assertEqual(self.service.render(self.visualizer), "<div></div>")

    def test_failed_filter_keeps_current_graph(self) -> None:
        graph = self.service.load(self.source, {"path": "data.json"})

        with self.assertRaises(ValueError):
            self.service.apply(lambda graph: filter_graph(graph, "age > abc"))

        self.assertIs(self.service.graph, graph)

    def test_reset_restores_loaded_graph(self) -> None:
        graph = self.service.load(self.source, {"path": "data.json"})
        self.service.apply(keep_first_node)

        self.service.reset()

        self.assertIs(self.service.graph, graph)

    def test_failed_load_keeps_previous_graph(self) -> None:
        graph = self.service.load(self.source, {"path": "data.json"})

        with self.assertRaises(ValueError):
            self.service.load(self.source, {})

        self.assertIs(self.service.graph, graph)

    def test_render_without_graph_is_rejected(self) -> None:
        with self.assertRaises(RuntimeError):
            self.service.render(self.visualizer)


if __name__ == "__main__":
    unittest.main()