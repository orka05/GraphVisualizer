import unittest
from datetime import date

from graph_api.model import AttributeValue, Node


class NodeTests(unittest.TestCase):
    def test_attribute_values_keep_their_types(self) -> None:
        node = Node(
            "1",
            {"name": "Alice", "age": 25, "height": 160.5, "born": date(2000, 1, 2)},
        )

        self.assertIsInstance(node.attributes["name"], str)
        self.assertIsInstance(node.attributes["age"], int)
        self.assertIsInstance(node.attributes["height"], float)
        self.assertEqual(node.attributes["born"], date(2000, 1, 2))

    def test_attributes_are_copied_from_input(self) -> None:
        source: dict[str, AttributeValue] = {"name": "Alice"}
        node = Node("1", source)

        source["name"] = "Tom"

        self.assertEqual(node.attributes["name"], "Alice")

    def test_empty_id_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Node("")
