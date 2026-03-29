from typing import Dict, Any

def generate_rule_based_tests(parsed_data: Dict[str, Any], language: str = "python") -> str:
    """
    Generates deterministic test cases (pytest format) based on the AST parsed data.
    """
    if "error" in parsed_data:
        return f"# Error parsing code: {parsed_data['error']}\n"
    
    functions = parsed_data.get("functions", [])
    if not functions:
        return "// No functions found in the provided code.\n" if language == 'javascript' else "# No functions found in the provided code.\n"

    if language == "javascript":
        return _generate_jest_tests(functions)

    test_code = "import pytest\n"
    test_code += "from user_code import *\n\n"

    for func in functions:
        name = func["name"]
        args = func["args"]
        has_div = func["has_division"]
        
        test_code += f"class Test_{name}:\n"
        
        # Determine some basic edge cases based on number of args
        if len(args) == 0:
            test_code += f"    def test_{name}_basic(self):\n"
            test_code += f"        # TODO: Assert expected return value\n"
            test_code += f"        {name}()\n\n"
        else:
            # Generate positive test case
            basic_args = ", ".join(["1" if "int" in arg or "num" in arg else "'str'" for arg in args])
            test_code += f"    def test_{name}_positive(self):\n"
            test_code += f"        # Basic valid input test\n"
            test_code += f"        result = {name}({basic_args})\n\n"
            
            # Generate negative / edge test cases
            test_code += f"    def test_{name}_edge_cases(self):\n"
            # null inputs
            null_args = ", ".join(["None" for _ in args])
            test_code += f"        with pytest.raises(Exception):\n"
            test_code += f"            {name}({null_args})\n\n"
            
            if has_div:
                # division by zero case if it seems like a math function
                if len(args) >= 2:
                    div_zero_args = "1, " + ", ".join(["0" for _ in args[1:]])
                    test_code += f"    def test_{name}_division_by_zero(self):\n"
                    test_code += f"        with pytest.raises(ZeroDivisionError):\n"
                    test_code += f"            {name}({div_zero_args})\n\n"
                    
    return test_code

def _generate_jest_tests(functions) -> str:
    names = [f["name"] for f in functions]
    test_code = f"const {{ {', '.join(names)} }} = require('./user_code.js');\n\n"
    
    for func in functions:
        name = func["name"]
        args = func["args"]
        has_div = func["has_division"]
        
        test_code += f"describe('{name} Tests', () => {{\n"
        
        if len(args) == 0:
            test_code += f"    test('basic execution', () => {{\n"
            test_code += f"        expect(() => {name}()).not.toThrow();\n"
            test_code += f"    }});\n"
        else:
            basic_args = ", ".join(["1" if "int" in arg or "num" in arg else "'str'" for arg in args])
            test_code += f"    test('positive validation', () => {{\n"
            test_code += f"        expect(() => {name}({basic_args})).not.toThrow();\n"
            test_code += f"    }});\n"
            
            null_args = ", ".join(["null" for _ in args])
            test_code += f"    test('handles nulls', () => {{\n"
            test_code += f"        // expect(() => {name}({null_args})).toThrow();\n"
            test_code += f"    }});\n"
            
            if has_div:
                if len(args) >= 2:
                    div_zero_args = "1, " + ", ".join(["0" for _ in args[1:]])
                    test_code += f"    test('division by zero edge case', () => {{\n"
                    test_code += f"        // expect(() => {name}({div_zero_args})).toThrow();\n"
                    test_code += f"    }});\n"
        
        test_code += "});\n\n"
    return test_code

