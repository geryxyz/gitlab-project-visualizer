
import networkx as nx
import pytest

from gitlab_visualizer.graph_builder import export_graphml
from gitlab_visualizer.yed_export import export_yed_graphml


@pytest.mark.parametrize(
    "graph_kind",
    ["relationship", "weekly_timeline"],
)
def test_styling_preserves_graph_data(tmp_path, graph_kind):
    graph = nx.DiGraph()
    graph.graph["graph_kind"] = graph_kind

    graph.add_node(
        "project:100",
        label="Example Project",
        entity_type="project",
    )

    if graph_kind == "relationship":
        graph.add_node(
            "member:42",
            label="GitLab member\nanna",
            entity_type="gitlab_member",
        )

        graph.add_edge(
            "member:42",
            "project:100",
            relationship="member_of",
        )

    else:
        graph.add_node(
            "week:100:1",
            label="Week 1\n3 commits",
            entity_type="activity_week",
            timeline_category="active_week",
            week_number=1,
            commit_count=3,
        )

        graph.add_node(
            "week:100:2",
            label="Week 2\n0 commits",
            entity_type="activity_week",
            timeline_category="inactive_week",
            week_number=2,
            commit_count=0,
        )

        graph.add_edge(
            "project:100",
            "week:100:1",
            relationship="timeline_start",
        )

        graph.add_edge(
            "week:100:1",
            "week:100:2",
            relationship="next_week",
        )

    plain_path = tmp_path / "plain.graphml"
    styled_path = tmp_path / "styled.graphml"

    export_graphml(graph, plain_path)
    export_yed_graphml(graph, styled_path)

    plain = nx.read_graphml(plain_path)
    styled = nx.read_graphml(styled_path)

    # Styling must not change graph structure.
    assert set(plain.nodes) == set(styled.nodes)
    assert set(plain.edges) == set(styled.edges)

    assert plain.is_directed() == styled.is_directed()

    # All original node attributes must be preserved.
    for node in plain.nodes:
        for key, value in plain.nodes[node].items():
            assert styled.nodes[node][key] == value

    # All original edge attributes must be preserved.
    for source, target in plain.edges:
        for key, value in plain.edges[
            source, target
        ].items():
            assert styled.edges[source, target][key] == value

    assert (
        plain.graph["graph_kind"]
        == styled.graph["graph_kind"]
    )
