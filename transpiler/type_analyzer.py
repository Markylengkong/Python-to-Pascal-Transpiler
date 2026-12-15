import ast


def collect_variables(tree: ast.AST) -> dict[str, str]:
    """Mengumpulkan variabel dan menentukan tipe Pascal-like ('integer' atau 'real')."""
    variables: dict[str, str] = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            inferred = _infer_expr_type(node.value)
            for target in node.targets:
                if isinstance(target, ast.Name):
                    if variables.get(target.id) != "real":
                        variables[target.id] = inferred
        elif isinstance(node, ast.For) and isinstance(node.target, ast.Name):
            variables.setdefault(node.target.id, "integer")

    return variables


def _infer_expr_type(expr: ast.AST) -> str:
    if isinstance(expr, ast.Constant) and isinstance(expr.value, float):
        return "real"
    if isinstance(expr, ast.BinOp):
        if isinstance(expr.op, ast.Div):
            return "real"
        if "real" in (_infer_expr_type(expr.left), _infer_expr_type(expr.right)):
            return "real"
    return "integer"