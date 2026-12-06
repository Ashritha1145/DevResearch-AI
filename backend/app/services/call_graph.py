import ast


class CallGraphVisitor(ast.NodeVisitor):

    def __init__(self, file_path):
        self.file_path = file_path
        self.scope = []
        self.current_function = None
        self.functions = []
        self.calls = []

    def visit_ClassDef(self, node):
        previous = self.current_function
        self.current_function = None
        self.scope.append(node.name)

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()
        self.current_function = previous

    def visit_FunctionDef(self, node):
        previous = self.current_function
        self.scope.append(node.name)

        name = ".".join(self.scope)
        function_id = (
            f"{self.file_path}:{name}:{node.lineno}"
        )

        self.current_function = function_id

        self.functions.append({
            "id": function_id,
            "name": name,
            "file_path": self.file_path,
            "start_line": node.lineno,
            "end_line": node.end_lineno
        })

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()
        self.current_function = previous

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        if self.current_function:
            self.calls.append({
                "caller": self.current_function,
                "callee": ast.unparse(node.func),
                "line": node.lineno
            })

        self.generic_visit(node)

    def visit_Lambda(self, node):
        pass


def build_call_graph(source_files):
    functions = []
    calls = []
    errors = []

    for file in source_files:
        path = file["file_path"]

        if not path.endswith(".py"):
            continue

        try:
            tree = ast.parse(file["content"])

            visitor = CallGraphVisitor(path)
            visitor.visit(tree)

            functions.extend(visitor.functions)
            calls.extend(visitor.calls)

        except SyntaxError as error:
            errors.append({
                "file_path": path,
                "error": str(error)
            })

    return {
        "total_functions": len(functions),
        "total_calls": len(calls),
        "functions": functions,
        "calls": calls,
        "errors": errors
    }
    