
from collections import defaultdict


def resolve_call_targets(call_graph):

    functions = call_graph.get("functions", [])
    calls = call_graph.get("calls", [])

    function_index = defaultdict(list)

    functions_by_id = {
        function["id"]: function
        for function in functions
    }

    for function in functions:
        key = (
            function["file_path"],
            function["name"]
        )

        function_index[key].append(function)

    resolved_calls = []
    unresolved_calls = []
    ambiguous_calls = []

    for call in calls:

        caller = functions_by_id.get(call["caller"])
        callee = call["callee"]

        if not caller:
            unresolved_calls.append(call)
            continue

        file_path = caller["file_path"]
        candidates = []

        if callee.isidentifier():

            candidates = function_index.get(
                (file_path, callee),
                []
            )

        elif callee.startswith("self."):

            class_name = caller["name"].rpartition(".")[0]
            method_name = callee[5:]

            if class_name and method_name.isidentifier():

                qualified_name = (
                    f"{class_name}.{method_name}"
                )

                candidates = function_index.get(
                    (file_path, qualified_name),
                    []
                )

        if len(candidates) == 1:

            target = candidates[0]

            resolved_calls.append({
                **call,
                "target_id": target["id"],
                "target_name": target["name"],
                "target_file": target["file_path"],
                "target_line": target["start_line"],
                "resolution": "static_candidate"
            })

        elif len(candidates) > 1:

            ambiguous_calls.append({
                **call,
                "candidates": [
                    item["id"]
                    for item in candidates
                ]
            })

        else:
            unresolved_calls.append(call)

    return {
        "total_calls": len(calls),
        "total_resolved": len(resolved_calls),
        "total_unresolved": len(unresolved_calls),
        "total_ambiguous": len(ambiguous_calls),
        "resolved_calls": resolved_calls,
        "unresolved_calls": unresolved_calls,
        "ambiguous_calls": ambiguous_calls
    }
