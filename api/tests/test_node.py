import unittest
from datetime import date, datetime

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

    def test_unsupported_attribute_types_are_rejected(self) -> None:
        for value in (None, True, [1], {"a": 1}, datetime(2000, 1, 2, 3, 4)):
            with self.subTest(value=value), self.assertRaises(TypeError):
                Node("1", {"x": value})  # type: ignore[dict-item]

    def test_unsupported_value_added_later_is_rejected(self) -> None:
        node = Node("1", {"age": 25})

        with self.assertRaises(TypeError):
            node.attributes["age"] = None  # type: ignore[assignment]
        with self.assertRaises(TypeError):
            node.attributes.update({"tags": ["a"]})  # type: ignore[dict-item]

        self.assertEqual(dict(node.attributes), {"age": 25})

    def test_non_str_attribute_name_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            Node("1", {1: "x"})  # type: ignore[dict-item]

    def test_empty_id_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Node("")
