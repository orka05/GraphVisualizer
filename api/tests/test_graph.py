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

    def test_undirected_graph_allows_one_edge_between_two_nodes(self) -> None:
        graph = Graph(directed=False)
        a, b = Node("a"), Node("b")
        graph.add_node(a)
        graph.add_node(b)
        graph.add_edge(Edge("ab", a, b))
        graph.add_edge(Edge("aa", a, a))

        with self.assertRaises(ValueError):
            graph.add_edge(Edge("ba", b, a))
        with self.assertRaises(ValueError):
            graph.add_edge(Edge("ab2", a, b))
        with self.assertRaises(ValueError):
            graph.add_edge(Edge("aa2", a, a))

        self.assertEqual([edge.id for edge in graph.edges], ["ab", "aa"])

    def test_returned_lists_do_not_change_graph(self) -> None:
        graph = Graph(directed=True)
        graph.add_node(Node("a"))

        graph.nodes.clear()
        graph.edges.append(Edge("e", Node("x"), Node("y")))

        self.assertEqual(len(graph.nodes), 1)
        self.assertEqual(graph.edges, [])

    def test_node_connected_to_edge_cannot_be_removed(self) -> None:
        graph = Graph(directed=True)
        a, b, c = Node("a"), Node("b"), Node("c")
        for node in (a, b, c):
            graph.add_node(node)
        graph.add_edge(Edge("ab", a, b))
        graph.add_edge(Edge("cc", c, c))

        for node_id in ("a", "b", "c"):
            with self.subTest(node_id=node_id), self.assertRaises(ValueError):
                graph.remove_node(node_id)

        self.assertEqual([node.id for node in graph.nodes], ["a", "b", "c"])

    def test_node_can_be_removed_after_its_edges(self) -> None:
        graph = Graph(directed=True)
        a, b = Node("a"), Node("b")
        graph.add_node(a)
        graph.add_node(b)
        ab = Edge("ab", a, b)
        graph.add_edge(ab)

        self.assertIs(graph.remove_edge("ab"), ab)
        self.assertIs(graph.remove_node("a"), a)

        self.assertIsNone(graph.get_edge("ab"))
        self.assertIsNone(graph.get_node("a"))
        self.assertEqual([node.id for node in graph.nodes], ["b"])

    def test_nodes_can_be_reconnected_after_undirected_edge_is_removed(self) -> None:
        graph = Graph(directed=False)
        a, b = Node("a"), Node("b")
        graph.add_node(a)
        graph.add_node(b)
        graph.add_edge(Edge("ab", a, b))

        graph.remove_edge("ab")
        graph.add_edge(Edge("ba", b, a))

        self.assertEqual([edge.id for edge in graph.edges], ["ba"])

    def test_removing_unknown_ids_is_rejected(self) -> None:
        graph = Graph(directed=True)

        with self.assertRaises(ValueError):
            graph.remove_node("missing")
        with self.assertRaises(ValueError):
            graph.remove_edge("missing")

    def test_subgraph_keeps_selected_nodes_and_edges_between_them(self) -> None:
        graph = Graph(directed=False)
        a, b, c = Node("a"), Node("b"), Node("c")
        for node in (a, b, c):
            graph.add_node(node)
        ab, bc = Edge("ab", a, b), Edge("bc", b, c)
        graph.add_edge(ab)
        graph.add_edge(bc)

        result = graph.subgraph(["b", "a"])

        self.assertFalse(result.directed)
        self.assertEqual([node.id for node in result.nodes], ["a", "b"])
        self.assertEqual(result.edges, [ab])
        self.assertIs(result.get_node("a"), a)
        self.assertEqual(len(graph.nodes), 3)
        self.assertEqual(len(graph.edges), 2)

    def test_subgraph_can_be_applied_successively(self) -> None:
        graph = Graph(directed=True)
        for node_id in ("a", "b", "c"):
            graph.add_node(Node(node_id))

        result = graph.subgraph(["a", "b"]).subgraph(["b"])

        self.assertEqual([node.id for node in result.nodes], ["b"])

    def test_subgraph_rejects_unknown_node_ids(self) -> None:
        graph = Graph(directed=True)
        graph.add_node(Node("a"))

        with self.assertRaises(ValueError):
            graph.subgraph(["a", "missing"])
