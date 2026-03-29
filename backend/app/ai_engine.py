import os
import google.generativeai as genai

def generate_ai_tests(code: str, rule_based_tests: str) -> str:
    """
    Skipping AI tests if no Gemini API Key is detected in the environment.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return ""
        
    try:
        genai.configure(api_key=api_key)
        
        prompt = f"""
You are an expert Python and JavaScript QA Engineer. I will provide you with a code snippet and an existing suite of rule-based tests.
Your job is to generate ADDITIONAL, highly sophisticated unit tests to maximize coverage.
Focus on complex edge cases, unexpected types, and logical boundaries.

CRITICAL INSTRUCTION:
You MUST add a human-readable explanation above EVERY test case you generate.
For example:
// This test ensures that when a negative number is passed, the function returns 0 to prevent a database crash.

User Code:
```
{code}
```

Existing Tests:
```
{rule_based_tests}
```

Respond ONLY with the complete code file containing the existing tests combined with your new tests. Do not include markdown formatting or any other text outside the code block.
"""
        
        # Dynamically find the correct model name that supports generateContent
        selected_model = 'gemini-1.5-flash' # fallback
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                if 'flash' in m.name or 'pro' in m.name or 'gemini' in m.name:
                    selected_model = m.name.replace('models/', '')
                    break
                    
        model = genai.GenerativeModel(selected_model)
        response = model.generate_content(prompt)
        ai_tests = response.text
        
        # Clean up markdown if the LLM still returns it
        if ai_tests.startswith("```python"):
            ai_tests = ai_tests[len("```python"):]
        elif ai_tests.startswith("```javascript"):
            ai_tests = ai_tests[len("```javascript"):]
        elif ai_tests.startswith("```"):
            ai_tests = ai_tests[len("```"):]
            
        if ai_tests.endswith("```"):
            ai_tests = ai_tests[:-3]
            
        return ai_tests.strip()
    except Exception as e:
        return f"\n# Error calling AI model: {e}\n"
