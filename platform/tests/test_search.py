import unittest
from datetime import date

from graph_api import Edge, Graph, Node
from graph_platform.search import search_graph


class SearchGraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = Graph(directed=True)
        self.milica = Node(
            "a", {"name": "Milica", "age": 25, "joined": date(2024, 5, 17)}
        )
        self.milan = Node("b", {"name": "Milan"})
        self.other = Node("unlisted")
        for node in (self.milica, self.milan, self.other):
            self.graph.add_node(node)

        self.matching_edge = Edge("ab", self.milica, self.milan)
        self.other_edge = Edge("bc", self.milan, self.other, {"label": "hidden"})
        self.graph.add_edge(self.matching_edge)
        self.graph.add_edge(self.other_edge)

    def test_matches_part_of_an_attribute_name(self) -> None:
        result = search_graph(self.graph, "oin")

        self.assertEqual(result.nodes, [self.milica])

    def test_matches_part_of_a_value_ignoring_case_and_outer_spaces(self) -> None:
        result = search_graph(self.graph, "  iLi  ")

        self.assertEqual(result.nodes, [self.milica])

    def test_matches_numeric_and_date_values_as_text(self) -> None:
        for query in ("25", "2024-05"):
            with self.subTest(query=query):
                self.assertEqual(search_graph(self.graph, query).nodes, [self.milica])

    def test_no_matches_returns_an_empty_graph(self) -> None:
        result = search_graph(self.graph, "missing")

        self.assertEqual(result.nodes, [])
        self.assertEqual(result.edges, [])

    def test_ignores_node_ids_and_edge_attributes(self) -> None:
        for query in ("unlisted", "hidden"):
            with self.subTest(query=query):
                self.assertEqual(search_graph(self.graph, query).nodes, [])

    def test_empty_or_whitespace_query_preserves_the_current_graph(self) -> None:
        for query in ("", " \t "):
            with self.subTest(query=query):
                result = search_graph(self.graph, query)
                self.assertEqual(result.nodes, self.graph.nodes)
                self.assertEqual(result.edges, self.graph.edges)

    def test_keeps_only_edges_between_matching_nodes(self) -> None:
        result = search_graph(self.graph, "Mil")

        self.assertTrue(result.directed)
        self.assertEqual(result.nodes, [self.milica, self.milan])
        self.assertEqual(result.edges, [self.matching_edge])
        self.assertEqual(self.graph.nodes, [self.milica, self.milan, self.other])
        self.assertEqual(self.graph.edges, [self.matching_edge, self.other_edge])

    def test_search_uses_the_supplied_subgraph(self) -> None:
        current_graph = self.graph.subgraph([self.milan.id, self.other.id])

        result = search_graph(current_graph, "Mil")

        self.assertEqual(result.nodes, [self.milan])
        self.assertEqual(result.edges, [])
