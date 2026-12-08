
"""Export NetworkX graphs with built-in yEd visual styling."""

from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

import networkx as nx


GRAPHML_NS = "http://graphml.graphdrawing.org/xmlns"
YED_NS = "http://www.yworks.com/xml/graphml"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"

ET.register_namespace("", GRAPHML_NS)
ET.register_namespace("y", YED_NS)


def _g(name: str) -> str:
    return f"{{{GRAPHML_NS}}}{name}"


def _y(name: str) -> str:
    return f"{{{YED_NS}}}{name}"


def _positions(
    graph: nx.DiGraph,
) -> dict[str, tuple[float, float]]:
    """Provide initial positions that yEd can refine."""

    if graph.graph.get("graph_kind") == "weekly_timeline":
        positions: dict[str, tuple[float, float]] = {}

        project_nodes = [
            n for n, d in graph.nodes(data=True)
            if d.get("entity_type") == "project"
        ]
        week_nodes = sorted(
            [
                n for n, d in graph.nodes(data=True)
                if d.get("entity_type") == "activity_week"
            ],
            key=lambda node: graph.nodes[node].get(
                "week_number", 0
            ),
        )

        for index, node in enumerate(project_nodes):
            positions[str(node)] = (0.0, index * 120.0)

        week_x_start = 230.0

        for index, week_node in enumerate(week_nodes):
            x = week_x_start + index * 230.0
            y = 40.0

            positions[str(week_node)] = (x, y)

            commit_nodes = sorted(
                [
                    target
                    for _, target, data in graph.out_edges(
                        week_node, data=True
                    )
                    if graph.nodes[target].get(
                        "entity_type"
                    ) == "timeline_commit"
                ]
            )

            for commit_index, commit_node in enumerate(commit_nodes):
                positions[str(commit_node)] = (
                    x,
                    140.0 + commit_index * 70.0,
                )

        return positions

    members = [
        n for n, d in graph.nodes(data=True)
        if d.get("entity_type") == "gitlab_member"
    ]
    authors = [
        n for n, d in graph.nodes(data=True)
        if d.get("entity_type") == "git_author"
    ]
    commits = [
        n for n, d in graph.nodes(data=True)
        if d.get("entity_type") == "commit"
    ]
    projects = [
        n for n, d in graph.nodes(data=True)
        if d.get("entity_type") == "project"
    ]

    positions = {}

    for i, node in enumerate(sorted(members)):
        positions[str(node)] = (20.0, i * 95.0)

    for i, node in enumerate(sorted(authors)):
        positions[str(node)] = (
            20.0,
            (len(members) + 1 + i) * 95.0,
        )

    for i, node in enumerate(sorted(commits)):
        positions[str(node)] = (350.0, i * 95.0)

    for i, node in enumerate(sorted(projects)):
        positions[str(node)] = (
            720.0,
            max(0, len(commits) - 1) * 47.5 + i * 95.0,
        )

    return positions


def export_yed_graphml(
    graph: nx.DiGraph,
    output: str | Path,
) -> None:
    """Export a graph with yEd graphics and original attributes."""

    # First generate ordinary NetworkX GraphML in memory.
    stream = BytesIO()
    nx.write_graphml(graph, stream)

    root = ET.fromstring(stream.getvalue())

    # Add yEd-specific graphics definitions.
    root.insert(
        0,
        ET.Element(
            _g("key"),
            {
                "id": "yed_nodes",
                "for": "node",
                "yfiles.type": "nodegraphics",
            },
        ),
    )
    root.insert(
        1,
        ET.Element(
            _g("key"),
            {
                "id": "yed_edges",
                "for": "edge",
                "yfiles.type": "edgegraphics",
            },
        ),
    )

    root.set(
        f"{{{XSI_NS}}}schemaLocation",
        (
            f"{GRAPHML_NS} "
            "http://www.yworks.com/xml/schema/graphml/1.1/ygraphml.xsd"
        ),
    )

    colors = {
        "timeline_commit": "#E5E7EB",
        "project": "#BBD7F0",
        "gitlab_member": "#C5E8D5",
        "git_author": "#F7DEAD",
        "commit": "#E5E7EB",
        "active_week": "#C5E8D5",
        "inactive_week": "#F7DEAD",
    }

    positions = _positions(graph)

    # Add visual styles to every node.
    for node in root.findall(f".//{_g('node')}"):
        node_id = node.attrib["id"]
        attributes = graph.nodes[node_id]

        category = (
            attributes.get("timeline_category")
            or attributes.get("entity_type", "")
        )

        color = colors.get(category, "#E5E7EB")
        label = str(attributes.get("label", node_id))

        lines = label.splitlines() or [label]

        width = max(
            135,
            min(320, max(len(line) for line in lines) * 7 + 34),
        )
        height = max(54, len(lines) * 18 + 20)

        x, y = positions.get(node_id, (0.0, 0.0))

        kind = attributes.get("entity_type", "")
        shape_type = (
            "ellipse" if kind == "git_author"
            else "roundrectangle"
        )

        data = ET.SubElement(
            node, _g("data"), {"key": "yed_nodes"}
        )
        shape = ET.SubElement(data, _y("ShapeNode"))

        ET.SubElement(
            shape,
            _y("Geometry"),
            {
                "x": str(x),
                "y": str(y),
                "width": str(width),
                "height": str(height),
            },
        )

        ET.SubElement(
            shape,
            _y("Fill"),
            {"color": color, "transparent": "false"},
        )

        ET.SubElement(
            shape,
            _y("BorderStyle"),
            {
                "color": "#64748B",
                "type": "line",
                "width": "1.0",
            },
        )

        node_label = ET.SubElement(
            shape,
            _y("NodeLabel"),
            {
                "modelName": "internal",
                "modelPosition": "c",
                "fontSize": "12",
                "textColor": "#1F2937",
                "alignment": "center",
            },
        )
        node_label.text = label

        ET.SubElement(
            shape, _y("Shape"), {"type": shape_type}
        )

    # Add directional edges without repetitive labels.
    for edge in root.findall(f".//{_g('edge')}"):
        data = ET.SubElement(
            edge, _g("data"), {"key": "yed_edges"}
        )
        styled_edge = ET.SubElement(
            data, _y("PolyLineEdge")
        )

        ET.SubElement(
            styled_edge,
            _y("Path"),
            {
                "sx": "0.0",
                "sy": "0.0",
                "tx": "0.0",
                "ty": "0.0",
            },
        )

        ET.SubElement(
            styled_edge,
            _y("LineStyle"),
            {
                "color": "#94A3B8",
                "type": "line",
                "width": "1.5",
            },
        )

        ET.SubElement(
            styled_edge,
            _y("Arrows"),
            {"source": "none", "target": "standard"},
        )

        ET.SubElement(
            styled_edge,
            _y("BendStyle"),
            {"smoothed": "false"},
        )

    ET.ElementTree(root).write(
        output,
        encoding="utf-8",
        xml_declaration=True,
    )
