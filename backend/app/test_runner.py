import os
import subprocess
import tempfile
import json
from typing import Dict, Any

def run_tests_with_coverage(user_code: str, test_code: str, language: str = "python") -> Dict[str, Any]:
    """
    Writes user code and test code to a temporary directory, runs pytest or jest with coverage,
    and extracts the results.
    """
    if language == "javascript":
        return _run_js_tests(user_code, test_code)
    else:
        return _run_python_tests(user_code, test_code)

def _run_python_tests(user_code: str, test_code: str) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write user code
        user_file_path = os.path.join(temp_dir, "user_code.py")
        with open(user_file_path, "w", encoding="utf-8") as f:
            f.write(user_code)
            
        # Write test code
        test_file_path = os.path.join(temp_dir, "test_generated.py")
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_code)
            
        # We need to run coverage and pytest
        # Setting PYTHONPATH to temp_dir so it finds user_code
        env = os.environ.copy()
        env["PYTHONPATH"] = temp_dir
        
        coverage_data_file = os.path.join(temp_dir, ".coverage")
        coverage_json_file = os.path.join(temp_dir, "coverage.json")
        pytest_report_file = os.path.join(temp_dir, "report.json")

        import sys
        
        cmd = [
            sys.executable, "-m", "coverage", "run", 
            "--data-file", coverage_data_file,
            "--source", "user_code",
            "-m", "pytest",
            test_file_path,
            "--json-report",
            f"--json-report-file={pytest_report_file}"
        ]
        
        try:
            # We don't check=True because pytest returns >0 if tests fail!
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=temp_dir)
            
            # Now generate coverage json report
            subprocess.run(
                [sys.executable, "-m", "coverage", "json", "--data-file", coverage_data_file, "-o", coverage_json_file],
                env=env,
                capture_output=True,
                cwd=temp_dir
            )
            
            # Read coverage
            coverage_data = {}
            if os.path.exists(coverage_json_file):
                with open(coverage_json_file, "r") as f:
                    coverage_data = json.load(f)
                    
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "coverage": coverage_data
            }
        except Exception as e:
            return {"error": str(e)}


def _run_js_tests(user_code: str, test_code: str) -> Dict[str, Any]:
    js_env_path = os.path.join(os.path.dirname(__file__), "..", "js_env")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        user_file_path = os.path.join(temp_dir, "user_code.js")
        with open(user_file_path, "w", encoding="utf-8") as f:
            f.write(user_code)
            
        test_file_path = os.path.join(temp_dir, "test_generated.test.js")
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_code)
            
        # Write a dummy package.json so Jest recognizes this temp_dir as the project root
        with open(os.path.join(temp_dir, "package.json"), "w", encoding="utf-8") as f:
            f.write("{}")
            
        env = os.environ.copy()
        jest_bin = os.path.join(js_env_path, "node_modules", ".bin", "jest.cmd") if os.name == "nt" else os.path.join(js_env_path, "node_modules", ".bin", "jest")
        coverage_dir = os.path.join(temp_dir, "coverage")
        
        cmd = [
            jest_bin, 
            "--coverage", 
            "--coverageDirectory", coverage_dir,
            "--passWithNoTests"
        ]
        
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=temp_dir)
            
            coverage_data = {}
            cov_file = os.path.join(coverage_dir, "coverage-final.json")
            if os.path.exists(cov_file):
                with open(cov_file, "r") as f:
                    coverage_data = json.load(f)
                    
            # Jest puts test results in stderr by default! If it passed, move it to stdout to prevent frontend red text.
            out = result.stdout
            err = result.stderr
            if result.returncode == 0 and err:
                out += "\n" + err
                err = ""

            return {
                "stdout": out,
                "stderr": err,
                "return_code": result.returncode,
                "coverage": coverage_data
            }
        except Exception as e:
            return {"error": str(e)}

