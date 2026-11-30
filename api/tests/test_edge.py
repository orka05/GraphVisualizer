import unittest
from datetime import date

from graph_api.model import Edge, Node


class EdgeTests(unittest.TestCase):
    def test_edge_connects_nodes_and_keeps_attribute_types(self) -> None:
        alice = Node("1")
        tom = Node("2")

        edge = Edge("e1", alice, tom, {"name": "Siblings", "since": date(2010, 5, 1)})

        self.assertIs(edge.source, alice)
        self.assertIs(edge.target, tom)
        self.assertIsInstance(edge.attributes["name"], str)
        self.assertEqual(edge.attributes["since"], date(2010, 5, 1))

    def test_empty_id_is_rejected(self) -> None:
        node = Node("1")

        with self.assertRaises(ValueError):
            Edge("", node, node)

    def test_unsupported_attribute_type_is_rejected(self) -> None:
        node = Node("1")

        with self.assertRaises(TypeError):
            Edge("e1", node, node, {"weight": None})  # type: ignore[dict-item]
