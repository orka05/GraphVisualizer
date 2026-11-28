import unittest

from graph_api.model import Edge, Graph, Node


class GraphTests(unittest.TestCase):
    def test_directed_graph_can_contain_cycles(self) -> None:
        graph = Graph(directed=True)
        a, b = Node("a"), Node("b")
        graph.add_node(a)
        graph.add_node(b)

        graph.add_edge(Edge("ab", a, b))
        graph.add_edge(Edge("ba", b, a))
        graph.add_edge(Edge("aa", a, a))

        self.assertTrue(graph.directed)
        self.assertEqual([edge.id for edge in graph.edges], ["ab", "ba", "aa"])

    def test_undirected_graph_can_be_disconnected(self) -> None:
        graph = Graph(directed=False)
        a, b, isolated = Node("a"), Node("b"), Node("isolated")
        for node in (a, b, isolated):
            graph.add_node(node)

        graph.add_edge(Edge("ab", a, b))

        self.assertFalse(graph.directed)
        self.assertEqual([node.id for node in graph.nodes], ["a", "b", "isolated"])
        self.assertEqual(len(graph.edges), 1)

    def test_nodes_and_edges_are_found_by_id(self) -> None:
        graph = Graph(directed=True)
        a = Node("a")
        graph.add_node(a)
        edge = Edge("aa", a, a)
        graph.add_edge(edge)

        self.assertIs(graph.get_node("a"), a)
        self.assertIs(graph.get_edge("aa"), edge)
        self.assertIsNone(graph.get_node("missing"))
        self.assertIsNone(graph.get_edge("missing"))

    def test_duplicate_ids_are_rejected(self) -> None:
        graph = Graph(directed=True)
        a = Node("a")
        graph.add_node(a)
        graph.add_edge(Edge("e", a, a))

        with self.assertRaises(ValueError):
            graph.add_node(Node("a"))
        with self.assertRaises(ValueError):
            graph.add_edge(Edge("e", a, a))

    def test_edge_endpoints_must_belong_to_graph(self) -> None:
        graph = Graph(directed=True)
        a = Node("a")
        graph.add_node(a)

        with self.assertRaises(ValueError):
            graph.add_edge(Edge("e1", a, Node("missing")))
        with self.assertRaises(ValueError):
            graph.add_edge(Edge("e2", a, Node("a")))

        self.assertEqual(graph.edges, [])

    def test_returned_lists_do_not_change_graph(self) -> None:
        graph = Graph(directed=True)
        graph.add_node(Node("a"))

        graph.nodes.clear()
        graph.edges.append(Edge("e", Node("x"), Node("y")))

        self.assertEqual(len(graph.nodes), 1)
        self.assertEqual(graph.edges, [])
