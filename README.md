# AI Test Case Generator Agent

A Streamlit application that uses a locally running Ollama model through LangChain to convert plain-English software requirements into structured manual test cases.

## Features

- Requirement input and AI requirement analysis
- Agent workflow: analyze requirement → select scenario categories → generate test cases
- Positive, negative, and edge-case scenarios
- Test case title, preconditions, steps, test data, expected result, and priority
- Python validation of model JSON responses
- Edit and delete generated test cases
- Save and reload previous generations using SQLite
- Export displayed test cases to CSV
- Error handling for empty/short input and model failures

## Technology stack

Python, Streamlit, Ollama, Llama 3.2, LangChain, SQLite, Pandas.

## 1. Install prerequisites (Ubuntu)

Install Python and pip if they are not already installed:

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv -y
```

Install Ollama using the official installation instructions:
https://ollama.com/download

Start Ollama (if it is not already running):

```bash
ollama serve
```

Open another terminal and download the model:

```bash
ollama pull llama3.2
```

Confirm that the model is available:

```bash
ollama list
```

## 2. Open the project

```bash
cd ai-test-case-generator-agent
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install Python dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run the application

Make sure Ollama is running, then execute:

```bash
streamlit run app.py
```

Streamlit will show a local address, usually:

```text
http://localhost:8501
```

## 4. How to use

1. Enter a software requirement in the text area.
2. Click **Generate test cases**.
3. The agent first analyzes the requirement and identifies the feature, purpose, scenario categories, assumptions, and clarifications.
4. The agent generates structured test cases using the local LLM.
5. Review and edit the table. Select IDs and click **Delete selected** to remove cases.
6. Click **Save to history** to store the requirement, analysis, and test cases in SQLite.
7. Click **Download CSV** to export the currently displayed cases.
8. Load a previous generation from the sidebar.

## Project structure

```text
ai-test-case-generator-agent/
├── app.py
├── agent.py
├── test_case_generator.py
├── prompts.py
├── database.py
├── export_utils.py
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite database (`test_cases.db`) is created automatically when the app starts.

## Agent workflow

```text
User requirement
      |
      v
Requirement analysis (LangChain + Ollama)
      |
      v
Identify feature, purpose, assumptions
and scenario categories
      |
      v
Test case generation (LangChain + Ollama)
      |
      v
Python JSON and field validation
      |
      v
Streamlit editable results table
      |
      +------> Edit / Delete
      |
      +------> Save to SQLite
      |
      +------> Export CSV
```

## Example requirement

```text
A user should be able to register using name, email, and password.
Email must be unique and password must contain at least 8 characters.
```

## Troubleshooting

### `ollama: command not found`
Install Ollama and reopen the terminal. Check installation with `ollama --version`.

### Model not found
Run:

```bash
ollama pull llama3.2
```

### Cannot connect to Ollama
Start the Ollama service:

```bash
ollama serve
```

If the service is already running, do not start a second server. Retry the app.

### Python import errors
Activate the project's virtual environment and reinstall:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Important note

AI-generated test cases are suggestions. A human tester must review them before using them for actual software testing. The model must not be treated as the source of truth for unspecified application rules.
