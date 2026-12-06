import ast
from collections import defaultdict
from pathlib import PurePosixPath

from .call_resolver import resolve_call_targets


def get_module_name(file_path):
    parts = list(PurePosixPath(file_path).parts)

    if parts[0] in ("src", "tests") and len(parts) > 1:
        parts = parts[1:]

    parts[-1] = parts[-1][:-3]

    if parts[-1] == "__init__":
        parts.pop()

    return ".".join(parts)


def get_import_bindings(file_path, source_code):
    bindings = defaultdict(set)

    module = get_module_name(file_path)

    package = (
        module if file_path.endswith("__init__.py")
        else module.rpartition(".")[0]
    )

    try:
        tree = ast.parse(source_code)
    except SyntaxError:
        return bindings

    for node in tree.body:

        if isinstance(node, ast.Import):
            for alias in node.names:
                bindings[
                    alias.asname or alias.name
                ].add(alias.name)

        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""

            if node.level:
                parts = package.split(".") if package else []

                if node.level > len(parts):
                    continue

                prefix = parts[:len(parts) - node.level + 1]

                base = ".".join(
                    prefix + ([base] if base else [])
                )

            for alias in node.names:
                if alias.name == "*":
                    continue

                target = ".".join(
                    part for part in (base, alias.name)
                    if part
                )

                bindings[
                    alias.asname or alias.name
                ].add(target)

    return bindings


def resolve_cross_file_calls(call_graph, source_files):

    result = resolve_call_targets(call_graph)

    functions = call_graph.get("functions", [])

    function_index = defaultdict(list)

    functions_by_id = {
        function["id"]: function
        for function in functions
    }

    for function in functions:
        module = get_module_name(function["file_path"])

        qualified_name = ".".join(
            part for part in (module, function["name"])
            if part
        )

        function_index[qualified_name].append(function)

    imports = {
        file["file_path"]: get_import_bindings(
            file["file_path"],
            file["content"]
        )
        for file in source_files
        if file["file_path"].endswith(".py")
    }

    resolved = list(result["resolved_calls"])
    ambiguous = list(result["ambiguous_calls"])
    unresolved = []

    cross_file_count = 0

    for call in result["unresolved_calls"]:

        caller = functions_by_id.get(call["caller"])

        if not caller:
            unresolved.append(call)
            continue

        callee = call["callee"]
        candidates = {}

        bindings = imports.get(caller["file_path"], {})

        for alias, targets in bindings.items():

            if callee == alias:
                suffix = ""
            elif callee.startswith(alias + "."):
                suffix = callee[len(alias):]
            else:
                continue

            for target in targets:
                qualified_name = target + suffix

                for function in function_index.get(
                    qualified_name, []
                ):
                    if function["file_path"] != caller["file_path"]:
                        candidates[function["id"]] = function

        if len(candidates) == 1:

            target = next(iter(candidates.values()))

            resolved.append({
                **call,
                "target_id": target["id"],
                "target_name": target["name"],
                "target_file": target["file_path"],
                "target_line": target["start_line"],
                "resolution": "cross_file_static_candidate"
            })

            cross_file_count += 1

        elif len(candidates) > 1:

            ambiguous.append({
                **call,
                "candidates": list(candidates)
            })

        else:
            unresolved.append(call)

    return {
        "total_calls": result["total_calls"],
        "total_resolved": len(resolved),
        "total_cross_file_resolved": cross_file_count,
        "total_unresolved": len(unresolved),
        "total_ambiguous": len(ambiguous),
        "resolved_calls": resolved,
        "unresolved_calls": unresolved,
        "ambiguous_calls": ambiguous
    }
