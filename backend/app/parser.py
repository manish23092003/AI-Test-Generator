import re
import ast
from typing import Dict, Any, List

def parse_python_code(code: str, language: str = "python") -> Dict[str, Any]:
    """
    Parses Code and extracts function definitions, logic patterns, and edge cases.
    """
    if language == 'javascript':
        return _parse_javascript(code)
        
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"error": f"Syntax error in code: {e}"}

    functions = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            func_data = {
                "name": node.name,
                "args": [arg.arg for arg in node.args.args],
                "has_division": False,
                "has_loops": False,
                "has_conditions": False,
                "returns": False
            }
            for child in ast.walk(node):
                if isinstance(child, ast.Div):
                    func_data["has_division"] = True
                if isinstance(child, (ast.For, ast.While)):
                    func_data["has_loops"] = True
                if isinstance(child, ast.If):
                    func_data["has_conditions"] = True
                if isinstance(child, ast.Return):
                    func_data["returns"] = True
            functions.append(func_data)

    return {"status": "success", "functions": functions}

def _parse_javascript(code: str) -> Dict[str, Any]:
    functions = []
    # simple Regex for matches like: function add(a, b)
    matches = re.finditer(r'function\s+([a-zA-Z0-9_]+)\s*\((.*?)\)', code)
    for match in matches:
        name = match.group(1)
        raw_args = match.group(2).split(',')
        args = [a.strip() for a in raw_args if a.strip()]
        
        has_div = '/' in code # naive fallback
        functions.append({
            "name": name,
            "args": args,
            "has_division": has_div,
        })
    return {"status": "success", "functions": functions}
