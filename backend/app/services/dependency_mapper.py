import ast
from pathlib import PurePosixPath


def build_dependency_map(parsed_files):
    module_index = {}
    file_modules = {}

    for file in parsed_files:
        path = file["file_path"]

        if not path.endswith(".py"):
            continue

        parts = list(PurePosixPath(path).parts)

        if parts[0] in ("src", "tests"):
            parts = parts[1:]

        parts[-1] = parts[-1][:-3]

        if parts[-1] == "__init__":
            parts.pop()

        module = ".".join(parts)

        module_index[module] = path
        file_modules[path] = module

    nodes = []
    edges = []
    seen = set()
    unresolved = []

    for file in parsed_files:
        path = file["file_path"]

        nodes.append({
            "id": path,
            "functions": len(file.get("functions", [])),
            "classes": len(file.get("classes", []))
        })

        module = file_modules.get(path, "")
        package = (
            module if path.endswith("/__init__.py")
            else module.rpartition(".")[0]
        )

        for statement in file.get("imports", []):
            candidates = []

            try:
                parsed = ast.parse(statement)
            except SyntaxError:
                continue

            for node in parsed.body:
                if isinstance(node, ast.Import):
                    candidates.extend(
                        alias.name for alias in node.names
                    )

                elif isinstance(node, ast.ImportFrom):
                    base = node.module or ""

                    if node.level:
                        parts = package.split(".") if package else []

                        if node.level > len(parts):
                            continue

                        keep = len(parts) - node.level + 1
                        prefix = parts[:keep]

                        base = ".".join(
                            prefix + ([base] if base else [])
                        )

                    for alias in node.names:
                        child = ".".join(
                            part for part in (base, alias.name)
                            if part
                        )

                        candidates.append(
                            child if child in module_index else base
                        )

            for imported in candidates:
                target = module_index.get(imported)

                if target and target != path:
                    key = (path, target)

                    if key not in seen:
                        seen.add(key)

                        edges.append({
                            "source": path,
                            "target": target,
                            "type": "imports"
                        })

                elif not target:
                    unresolved.append({
                        "source": path,
                        "module": imported
                    })

    return {
        "total_files": len(nodes),
        "total_dependencies": len(edges),
        "nodes": nodes,
        "edges": edges,
        "unresolved_imports": unresolved
    }