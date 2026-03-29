from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from parser import parse_python_code
from rule_engine import generate_rule_based_tests
from ai_engine import generate_ai_tests
from test_runner import run_tests_with_coverage

app = FastAPI(title="AI Test Case Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CodeRequest(BaseModel):
    code: str
    language: str = "python"

class RunRequest(BaseModel):
    code: str
    tests: str
    language: str = "python"

@app.post("/generate-tests")
async def generate_tests(req: CodeRequest):
    # 1. Parse code
    parsed_data = parse_python_code(req.code, req.language)
    
    # 2. Rule based generation
    rule_tests = generate_rule_based_tests(parsed_data, req.language)
    
    # 3. AI based enhancement
    if "error" in parsed_data:
        return {"tests": rule_tests}
        
    ai_tests = generate_ai_tests(req.code, rule_tests)
    if not ai_tests or "Error calling AI" in ai_tests or "skipped" in ai_tests:
        final_tests = rule_tests + ai_tests
    else:
        final_tests = ai_tests
        
    return {"tests": final_tests}

@app.post("/run-tests")
async def run_tests(req: RunRequest):
    result = run_tests_with_coverage(req.code, req.tests, req.language)
    return result

@app.post("/coverage")
async def get_coverage(req: RunRequest):
    result = run_tests_with_coverage(req.code, req.tests, req.language)
    if "coverage" in result:
        return {"coverage": result["coverage"]}
    return {"error": "Could not extract coverage data"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
