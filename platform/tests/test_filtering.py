import unittest
from datetime import date

from graph_api import Edge, Graph, Node
from graph_platform import filter_graph


class FilteringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = Graph(directed=False)
        alice = Node("alice", {"age": 18, "name": "Alice Smith", "score": 9.5})
        bob = Node("bob", {"age": 25, "born": date(2000, 1, 2)})
        charlie = Node("charlie", {"name": "Charlie"})
        for node in (alice, bob, charlie):
            self.graph.add_node(node)
        self.graph.add_edge(Edge("ab", alice, bob))
        self.graph.add_edge(Edge("bc", bob, charlie))

    def test_all_comparators_return_matching_nodes(self) -> None:
        cases = {
            "age == 18": ["alice"],
            "age != 18": ["bob"],
            "age > 18": ["bob"],
            "age>=18": ["alice", "bob"],
            "age < 25": ["alice"],
            "age <= 25": ["alice", "bob"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                result = filter_graph(self.graph, query)
                self.assertEqual([node.id for node in result.nodes], expected)

    def test_filters_using_the_attribute_type(self) -> None:
        cases = {
            "name == Alice Smith": ["alice"],
            "score > 9.25": ["alice"],
            "born >= 2000-01-01": ["bob"],
            "unknown == value": [],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                result = filter_graph(self.graph, query)
                self.assertEqual([node.id for node in result.nodes], expected)

    def test_filter_removes_only_enclosing_single_quotes(self) -> None:
        self.graph.add_node(Node("obrien", {"name": "O'Brien"}))
        self.graph.add_node(Node("empty", {"name": ""}))
        self.graph.add_node(Node("quoted", {"name": "'Alice Smith'"}))
        cases = {
            "name == 'Alice Smith'": ["alice"],
            "name == 'O'Brien'": ["obrien"],
            "name == ''": ["empty"],
            "name == ''Alice Smith''": ["quoted"],
            "age >= '18'": ["alice", "bob"],
        }
        for query, expected in cases.items():
            with self.subTest(query=query):
                result = filter_graph(self.graph, query)
                self.assertEqual([node.id for node in result.nodes], expected)

    def test_filters_can_be_chained_and_keep_only_internal_edges(self) -> None:
        adults = filter_graph(self.graph, "age >= 18")
        older_adults = filter_graph(adults, "age > 18")

        self.assertFalse(adults.directed)
        self.assertEqual([edge.id for edge in adults.edges], ["ab"])
        self.assertEqual([node.id for node in older_adults.nodes], ["bob"])
        self.assertEqual(older_adults.edges, [])
        self.assertEqual([edge.id for edge in self.graph.edges], ["ab", "bc"])

    def test_rejects_malformed_queries_and_incompatible_values(self) -> None:
        for query in ("", "age", "age = 18", "age === 18", "age >=", ">= 18"):
            with self.subTest(query=query), self.assertRaises(ValueError):
                filter_graph(self.graph, query)

        cases = {
            "age >= 18.5": "Expected int",
            "score == high": "Expected float",
            "born == 2000-02-30": "Expected date",
        }
        for query, expected in cases.items():
            with self.subTest(query=query), self.assertRaisesRegex(ValueError, expected):
                filter_graph(self.graph, query)
