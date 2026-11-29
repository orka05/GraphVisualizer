"""Text search over graph node attributes."""

from graph_api import Graph


def search_graph(graph: Graph, query: str) -> Graph:
    """Return the subgraph of nodes with an attribute name or value matching query.

    Matching is case-insensitive and ignores surrounding whitespace in the
    query. An empty query returns the input graph.
    """
    normalized_query = query.strip().casefold()
    if not normalized_query:
        return graph

    matching_node_ids = (
        node.id
        for node in graph.nodes
        if any(
            normalized_query in name.casefold()
            or normalized_query in str(value).casefold()
            for name, value in node.attributes.items()
        )
    )
    return graph.subgraph(matching_node_ids)
