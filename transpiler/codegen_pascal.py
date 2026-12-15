import ast


class PascalCodeGenerator:
    def __init__(self, program_name: str = "MAIN_PROGRAM", var_types: dict[str, str] | None = None):
        self.program_name = "".join(c if c.isalnum() or c == "_" else "_" for c in program_name.upper()) or "MAIN_PROGRAM"
        self.var_types = var_types or {}

    def generate(self, tree: ast.Module) -> str:
        lines: list[str] = [f"PROGRAM {self.program_name};"]

        if self.var_types:
            grouped: dict[str, list[str]] = {}
            for var_name, vtype in self.var_types.items():
                grouped.setdefault(vtype, []).append(var_name)
            lines.append("VAR")
            for vtype, names in grouped.items():
                lines.append(f"    {', '.join(names)}: {vtype};")

        lines.append("BEGIN")
        for stmt in tree.body:
            lines.extend(self._emit_stmt(stmt, indent=1))
        lines.append("END.")
        return "\n".join(lines)

    def _emit_stmt(self, stmt: ast.stmt, indent: int) -> list[str]:
        pad = "    " * indent

        # 1. Assignment (num1 = 10 -> num1 := 10;)
        if isinstance(stmt, ast.Assign):
            val_code = self._emit_expr(stmt.value)
            out: list[str] = []
            for target in stmt.targets:
                if isinstance(target, ast.Name):
                    out.append(f"{pad}{target.id} := {val_code};")
            return out

        # 2. Print statement (print(...) -> WRITELN(...) atau WRITE(...))
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            func = stmt.value.func
            if isinstance(func, ast.Name) and func.id == "print":
                return [self._emit_print(stmt.value, pad)]

        # 3. Conditional IF / ELSE
        if isinstance(stmt, ast.If):
            cond = self._emit_expr(stmt.test)
            lines = [f"{pad}IF ({cond}) THEN", f"{pad}BEGIN"]
            for sub in stmt.body:
                lines.extend(self._emit_stmt(sub, indent + 1))

            if stmt.orelse:
                lines.append(f"{pad}END")
                lines.append(f"{pad}ELSE")
                lines.append(f"{pad}BEGIN")
                for sub in stmt.orelse:
                    lines.extend(self._emit_stmt(sub, indent + 1))
                lines.append(f"{pad}END;")
            else:
                lines.append(f"{pad}END;")
            return lines

        # 4. Loop FOR ... IN RANGE(...)
        if isinstance(stmt, ast.For) and isinstance(stmt.target, ast.Name):
            var_name = stmt.target.id
            start_code, end_code = self._parse_range(stmt.iter)
            lines = [f"{pad}FOR {var_name} := {start_code} TO {end_code} DO", f"{pad}BEGIN"]
            for sub in stmt.body:
                lines.extend(self._emit_stmt(sub, indent + 1))
            lines.append(f"{pad}END;")
            return lines

        return [f"{pad}(* Unsupported statement: {type(stmt).__name__} *)"]

    def _emit_print(self, call: ast.Call, pad: str) -> str:
        end_val = None
        for kw in call.keywords:
            if kw.arg == "end" and isinstance(kw.value, ast.Constant):
                end_val = str(kw.value.value)

        args_parts: list[str] = []
        for idx, arg in enumerate(call.args):
            code = self._emit_expr(arg)
            if idx == 0 and isinstance(arg, ast.Constant) and isinstance(arg.value, str) and len(call.args) > 1:
                if not arg.value.endswith(" "):
                    escaped = (arg.value + " ").replace("'", "''")
                    code = f"'{escaped}'"
            args_parts.append(code)

        if end_val is not None:
            if end_val != "":
                escaped_end = end_val.replace("'", "''")
                args_parts.append(f"'{escaped_end}'")
            else:
                args_parts.append("' '")
            return f"{pad}WRITE({', '.join(args_parts)});"

        if not args_parts:
            return f"{pad}WRITELN;"
        return f"{pad}WRITELN({', '.join(args_parts)});"

    def _parse_range(self, iter_node: ast.AST) -> tuple[str, str]:
        if isinstance(iter_node, ast.Call) and isinstance(iter_node.func, ast.Name) and iter_node.func.id == "range":
            args = iter_node.args
            if len(args) == 1:
                return "0", self._adjust_upper_bound(args[0])
            if len(args) >= 2:
                return self._emit_expr(args[0]), self._adjust_upper_bound(args[1])
        return "1", "10"

    def _adjust_upper_bound(self, node: ast.AST) -> str:
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            return str(node.value - 1)
        return f"({self._emit_expr(node)} - 1)"

    def _emit_expr(self, expr: ast.AST) -> str:
        if isinstance(expr, ast.Constant):
            if isinstance(expr.value, str):
                escaped = expr.value.replace("'", "''")
                return f"'{escaped}'"
            return str(expr.value)

        if isinstance(expr, ast.Name):
            return expr.id

        if isinstance(expr, ast.BinOp):
            left = self._emit_expr(expr.left)
            right = self._emit_expr(expr.right)
            op_map = {
                ast.Add: "+",
                ast.Sub: "-",
                ast.Mult: "*",
                ast.Div: "/",
                ast.FloorDiv: "DIV",
                ast.Mod: "MOD",
            }
            op_str = op_map.get(type(expr.op), "?")
            if isinstance(expr.op, ast.Mod):
                return f"({left} MOD {right})"
            return f"{left} {op_str} {right}"

        if isinstance(expr, ast.Compare) and len(expr.ops) == 1 and len(expr.comparators) == 1:
            left = self._emit_expr(expr.left)
            right = self._emit_expr(expr.comparators[0])
            cmp_map = {
                ast.Gt: ">",
                ast.Lt: "<",
                ast.GtE: ">=",
                ast.LtE: "<=",
                ast.Eq: "=",
                ast.NotEq: "<>",
            }
            op_str = cmp_map.get(type(expr.ops[0]), "=")
            return f"{left}{op_str}{right}"

        return "(* unsupported expr *)"