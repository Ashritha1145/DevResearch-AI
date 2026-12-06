from collections import Counter


def build_knowledge_graph(
    parsed_files,
    dependency_map,
    call_graph,
    call_resolution
):
    nodes = {}
    edges = []

    def add_node(node_id, node_type, **data):
        nodes[node_id] = {
            "id": node_id,
            "type": node_type,
            **data
        }

    def add_edge(source, target, relation, **data):
        if source in nodes and target in nodes:
            edges.append({
                "source": source,
                "target": target,
                "type": relation,
                **data
            })

    classes_by_file = {}

    for file in parsed_files:
        path = file["file_path"]
        file_id = f"file:{path}"

        add_node(
            file_id,
            "file",
            name=path.split("/")[-1],
            file_path=path,
            language=file.get("language")
        )

        classes_by_file[path] = []

        for cls in file.get("classes", []):
            class_id = (
                f"class:{path}:"
                f"{cls['name']}:{cls['start_line']}"
            )

            add_node(
                class_id,
                "class",
                name=cls["name"],
                file_path=path,
                start_line=cls["start_line"],
                end_line=cls["end_line"]
            )

            classes_by_file[path].append(
                nodes[class_id]
            )

            add_edge(
                file_id,
                class_id,
                "defines"
            )

    for function in call_graph.get("functions", []):
        function_id = f"function:{function['id']}"
        path = function["file_path"]

        add_node(
            function_id,
            "function",
            name=function["name"],
            file_path=path,
            start_line=function["start_line"],
            end_line=function["end_line"]
        )

        add_edge(
            f"file:{path}",
            function_id,
            "defines"
        )

        containing_classes = [
            cls
            for cls in classes_by_file.get(path, [])
            if cls["start_line"] <= function["start_line"]
            and cls["end_line"] >= function["end_line"]
        ]

        if containing_classes:
            parent = min(
                containing_classes,
                key=lambda cls:
                    cls["end_line"] - cls["start_line"]
            )

            add_edge(
                parent["id"],
                function_id,
                "contains"
            )

    for dependency in dependency_map.get("edges", []):
        add_edge(
            f"file:{dependency['source']}",
            f"file:{dependency['target']}",
            "imports"
        )

    for call in call_resolution.get("resolved_calls", []):
        add_edge(
            f"function:{call['caller']}",
            f"function:{call['target_id']}",
            "calls",
            line=call.get("line"),
            resolution=call.get("resolution")
        )

    node_counts = Counter(
        node["type"]
        for node in nodes.values()
    )

    edge_counts = Counter(
        edge["type"]
        for edge in edges
    )

    return {
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "node_types": dict(node_counts),
        "edge_types": dict(edge_counts),
        "unresolved_calls": call_resolution.get(
            "total_unresolved", 0
        ),
        "ambiguous_calls": call_resolution.get(
            "total_ambiguous", 0
        ),
        "nodes": list(nodes.values()),
        "edges": edges
    }
