"""Filter graphs by node attributes."""

import operator
import re
from datetime import date

from graph_api import AttributeValue, Graph


_QUERY = re.compile(r"([^<>=!]+?)\s*(==|!=|>=|<=|>|<)\s*([^\s<>=!].*)")
_COMPARATORS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}


def filter_graph(graph: Graph, query: str) -> Graph:
    """Return the subgraph of nodes matching an attribute comparison.

    An enclosing pair of single quotes is removed before parsing the value
    using the type of the attribute on each node.
    Dates use YYYY-MM-DD. Nodes without the attribute are skipped.
    Raise ValueError for a malformed query or an incompatible value.
    """
    match = _QUERY.fullmatch(query.strip())
    if match is None:
        raise ValueError("Expected a filter such as 'age >= 18'.")

    attribute, symbol, raw_value = match.groups()
    attribute = attribute.strip()
    if not attribute:
        raise ValueError("The filter must specify an attribute name.")
    if len(raw_value) >= 2 and ((raw_value.startswith("'") and raw_value.endswith("'")) or (raw_value.startswith('"') and raw_value.endswith('"'))):
        raw_value = raw_value[1:-1]

    compare = _COMPARATORS[symbol]
    parsed_values: dict[type[AttributeValue], AttributeValue] = {}
    selected: list[str] = []
    for node in graph.nodes:
        if attribute not in node.attributes:
            continue
        value = node.attributes[attribute]
        value_type = type(value)
        if value_type not in parsed_values:
            parsed_values[value_type] = _parse_value(raw_value, value, attribute)
        if compare(value, parsed_values[value_type]):
            selected.append(node.id)

    return graph.subgraph(selected)


def _parse_value(raw_value: str, example: AttributeValue, attribute: str) -> AttributeValue:
    try:
        if isinstance(example, date):
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw_value):
                raise ValueError("Expected YYYY-MM-DD.")
            return date.fromisoformat(raw_value)
        if isinstance(example, float):
            return float(raw_value)
        if isinstance(example, int):
            return int(raw_value)
        return raw_value
    except ValueError as error:
        expected = "date (YYYY-MM-DD)" if isinstance(example, date) else type(example).__name__
        raise ValueError(
            f"Invalid value {raw_value!r} for attribute {attribute!r}. Expected {expected}."
        ) from error
