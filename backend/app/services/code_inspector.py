"""Heuristic Python source inspection. Never executes repository code."""
import ast
from collections import Counter


def inspect_source_files(files):
    findings = []
    checked = 0
    skipped = []

    def add(path, node, rule, priority, message, suggestion):
        findings.append({"file_path": path, "line": node.lineno,
                         "rule": rule, "priority": priority,
                         "message": message, "suggestion": suggestion})

    for file in files:
        path = file["file_path"]
        if not path.endswith(".py"):
            continue
        try:
            tree = ast.parse(file["content"], filename=path)
        except (SyntaxError, ValueError) as error:
            skipped.append(path)
            findings.append({"file_path": path, "line": getattr(error, "lineno", None),
                             "rule": "PY001", "priority": "high",
                             "message": "Source could not be parsed.",
                             "suggestion": "Check Python version compatibility and syntax at the indicated line."})
            continue
        checked += 1
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                for default in node.args.defaults + node.args.kw_defaults:
                    if isinstance(default, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)):
                        add(path, default, "PY002", "medium", "Mutable default argument may be shared between calls.", "Consider a None default and initialize a new value inside the function.")
            elif isinstance(node, ast.ExceptHandler):
                if node.type is None:
                    add(path, node, "PY003", "medium", "Bare except catches even interruption and exit signals.", "Catch the specific expected exception types where possible.")
                elif isinstance(node.type, ast.Name) and node.type.id in {"Exception", "BaseException"} and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    add(path, node, "PY004", "medium", "Broad exception handler silently ignores failures.", "Catch expected exceptions and consider reporting or handling the failure explicitly.")
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
                add(path, node, "PY005", "review", "Call named eval or exec may execute dynamic code.", "Check the actual binding and input trust boundary; avoid executing untrusted text.")
    findings.sort(key=lambda f: (f["file_path"], f["line"] or 0, f["rule"]))
    return {"python_files_checked": checked, "python_files_unparsed": skipped,
            "total_findings": len(findings), "priority_counts": dict(Counter(f["priority"] for f in findings)),
            "findings": findings,
            "limitations": "Heuristic static findings require manual review; a finding is not proof of a bug. No repository code was executed. No findings does not establish correctness or security."}
