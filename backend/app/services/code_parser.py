import tree_sitter
import tree_sitter_python

PY_LANGUAGE = tree_sitter.Language(tree_sitter_python.language())
PY_PARSER = tree_sitter.Parser(PY_LANGUAGE)


def parse_source_file(file_path, source_code):
    if not file_path.lower().endswith(".py"):
        return {
            "file_path": file_path,
            "language": None,
            "functions": [],
            "classes": [],
            "imports": [],
            "error": "Currently supported: Python"
        }

    source_bytes = source_code.encode("utf-8")
    tree = PY_PARSER.parse(source_bytes)

    functions = []
    classes = []
    imports = []

    def walk(node):
        if node.type == "function_definition":
            name_node = node.child_by_field_name("name")
            if name_node:
                functions.append({
                    "name": source_bytes[name_node.start_byte:name_node.end_byte].decode(),
                    "start_line": node.start_point.row + 1,
                    "end_line": node.end_point.row + 1
                })

        elif node.type == "class_definition":
            name_node = node.child_by_field_name("name")
            if name_node:
                classes.append({
                    "name": source_bytes[name_node.start_byte:name_node.end_byte].decode(),
                    "start_line": node.start_point.row + 1,
                    "end_line": node.end_point.row + 1
                })

        elif node.type in ("import_statement", "import_from_statement"):
            imports.append(
                source_bytes[node.start_byte:node.end_byte].decode()
            )

        for child in node.children:
            walk(child)

    walk(tree.root_node)

    return {
        "file_path": file_path,
        "language": "python",
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "syntax_errors": tree.root_node.has_error
    }
