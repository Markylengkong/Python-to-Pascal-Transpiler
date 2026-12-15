import ast


def parse_python_code(source_code: str) -> ast.Module:
    """Mengubah teks kode Python menjadi struktur AST."""
    return ast.parse(source_code)