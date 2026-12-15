import re
from .codegen_pascal import PascalCodeGenerator
from .lexer_parser import parse_python_code
from .type_analyzer import collect_variables


def _detect_program_name(source_code: str, fallback: str = "MAIN_PROGRAM") -> str:
    match = re.search(r"#\s*Program\s+([A-Za-z0-9_]+)", source_code, re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return fallback.upper()


def transpile_python_to_pascal(source_code: str, program_name: str = "HELLOWORLD") -> str:
    detected_name = _detect_program_name(source_code, fallback=program_name)
    tree = parse_python_code(source_code)
    var_types = collect_variables(tree)
    generator = PascalCodeGenerator(program_name=detected_name, var_types=var_types)
    return generator.generate(tree)