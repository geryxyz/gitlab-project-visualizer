
import xml.etree.ElementTree as ET

import networkx as nx

from gitlab_visualizer.yed_export import export_yed_graphml


GRAPHML_NS = "http://graphml.graphdrawing.org/xmlns"
YED_NS = "http://www.yworks.com/xml/graphml"

NS = {
    "g": GRAPHML_NS,
    "y": YED_NS,
}


def node_color(root, node_id):
    node = root.find(
        f".//g:node[@id='{node_id}']",
        NS,
    )
    assert node is not None

    fill = node.find(
        "g:data/y:ShapeNode/y:Fill",
        NS,
    )
    assert fill is not None

    return fill.attrib["color"]


def test_styled_relationship_graphml(tmp_path):
    graph = nx.DiGraph()

    graph.graph["graph_kind"] = "relationship"

    graph.add_node(
        "project:100",
        label="Project\nExample Project",
        entity_type="project",
    )
    graph.add_node(
        "member:42",
        label="GitLab member\nanna",
        entity_type="gitlab_member",
    )
    graph.add_node(
        "git-author:test",
        label="Git author (unverified)\nAnna",
        entity_type="git_author",
    )
    graph.add_node(
        "commit:abc",
        label="Commit abc\nInitial implementation",
        entity_type="commit",
    )

    graph.add_edge(
        "member:42",
        "project:100",
        relationship="member_of",
    )
    graph.add_edge(
        "git-author:test",
        "commit:abc",
        relationship="declared_author",
    )
    graph.add_edge(
        "commit:abc",
        "project:100",
        relationship="belongs_to",
    )

    output = tmp_path / "styled-relationship.graphml"

    export_yed_graphml(graph, output)

    assert output.exists()

    root = ET.parse(output).getroot()

    assert node_color(root, "project:100") == "#BBD7F0"
    assert node_color(root, "member:42") == "#C5E8D5"
    assert node_color(root, "git-author:test") == "#F7DEAD"
    assert node_color(root, "commit:abc") == "#E5E7EB"

    label = root.find(
        ".//g:node[@id='commit:abc']/"
        "g:data/y:ShapeNode/y:NodeLabel",
        NS,
    )

    assert label is not None
    assert "Initial implementation" in label.text

    restored = nx.read_graphml(output)

    assert restored.number_of_nodes() == 4
    assert restored.number_of_edges() == 3
    assert restored.has_edge(
        "git-author:test", "commit:abc"
    )
    assert (
        restored.edges[
            "git-author:test", "commit:abc"
        ]["relationship"]
        == "declared_author"
    )


def test_styled_timeline_graphml(tmp_path):
    graph = nx.DiGraph()

    graph.graph["graph_kind"] = "weekly_timeline"

    graph.add_node(
        "project:100",
        label="Project: Example",
        entity_type="project",
        timeline_category="project",
    )
    graph.add_node(
        "week:100:1",
        label="Week 1",
        entity_type="activity_week",
        timeline_category="active_week",
        week_number=1,
        commit_count=3,
    )
    graph.add_node(
        "week:100:2",
        label="Week 2",
        entity_type="activity_week",
        timeline_category="inactive_week",
        week_number=2,
        commit_count=0,
    )
    graph.add_node(
        "timeline-commit:abc123",
        label="abc123",
        entity_type="timeline_commit",
    )

    graph.add_edge("project:100", "week:100:1")
    graph.add_edge("week:100:1", "week:100:2")
    graph.add_edge("week:100:1", "timeline-commit:abc123")

    output = tmp_path / "styled-timeline.graphml"

    export_yed_graphml(graph, output)

    root = ET.parse(output).getroot()

    assert node_color(root, "project:100") == "#BBD7F0"
    assert node_color(root, "week:100:1") == "#C5E8D5"
    assert node_color(root, "week:100:2") == "#F7DEAD"
    assert node_color(root, "timeline-commit:abc123") == "#E5E7EB"

    restored = nx.read_graphml(output)

    assert restored.nodes["week:100:1"]["commit_count"] == 3
    assert restored.nodes["week:100:2"]["commit_count"] == 0

    first_geometry = root.find(
        ".//g:node[@id='week:100:1']/"
        "g:data/y:ShapeNode/y:Geometry",
        NS,
    )
    second_geometry = root.find(
        ".//g:node[@id='week:100:2']/"
        "g:data/y:ShapeNode/y:Geometry",
        NS,
    )
    commit_geometry = root.find(
        ".//g:node[@id='timeline-commit:abc123']/"
        "g:data/y:ShapeNode/y:Geometry",
        NS,
    )

    assert first_geometry is not None
    assert second_geometry is not None
    assert commit_geometry is not None

    assert float(first_geometry.attrib["x"]) < float(
        second_geometry.attrib["x"]
    )

    # Commit node should be placed below its week node.
    assert float(commit_geometry.attrib["y"]) > float(
        first_geometry.attrib["y"]
    )