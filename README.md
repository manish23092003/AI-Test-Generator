# AI-Powered Test Case Generator

A production-ready full-stack application that automatically generates, executes, and analyzes Pytest unit tests for Python code using Abstract Syntax Tree (AST) parsing and AI-driven logic.

## 🚀 Features

- **Code Understanding Engine**: Parses Python code via AST to extract metadata, arguments, loops, and conditions.
- **Rule-Based & AI Generation**: Deterministically generates edge-cases and basic valid test cases, while using an LLM (OpenAI) to generate sophisticated edge cases.
- **Dynamic Test Execution**: Safely creates a temporary environment to execute the generated pytest module against the provided function.
- **Coverage Analysis**: Calculates uncovered lines and structural coverage.
- **Modern UI**: Dark-themed React application with a Monaco Editor for a great UX. Includes syntax highlighting, loading states, file export (copy/download), and tabbed execution views.

## 🏗️ Architecture

- **Backend**: Python 3, FastAPI, Pytest, Coverage, OpenAI API
- **Frontend**: React (Vite), Tailwind CSS v4, Monaco Editor, Axios

## 🛠️ How to Run

### 1. Start the Backend
```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
pip install -r requirements.txt

# (Optional) Export your OpenAI API Key for AI tests
set OPENAI_API_KEY=your_key_here

python app/main.py
```
The FastAPI backend will start on `http://127.0.0.1:8000`. 
API docs available at `http://127.0.0.1:8000/docs`.

### 2. Start the Frontend
```bash
cd frontend
npm install
npm run dev
```
The React frontend will start on `http://localhost:5173`. Open this in your browser to start generating tests!

## 📸 Usage

1. Paste your python code into the left editor panel.
2. Click **Generate Tests**. Wait for the API to compile rule-based and AI-based responses.
3. Review the code. If satisfied, click **Run Tests** to see if your code passes the generated assertions.
4. Click **Check Coverage** to see if your code is adequately tested.
5. Hit the **Download** or **Copy** button on the top right of the code preview to save your new test cases.
