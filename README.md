# Single Agent Creation with Tools — Week 3

A small, runnable single-agent application built with Python, Google Gemini, and Streamlit. The agent decides when to call a tool, receives the tool result, and then produces a user-facing answer.

## Features

- **One agent:** a single Gemini-powered agent handles each user request.
- **Tool calling:** the agent can call three Python tools:
  1. `calculator` — safe arithmetic with parentheses.
  2. `get_current_datetime` — current local date and time.
  3. `count_words` — counts whitespace-separated words.
- **Controlled execution:** tool names are allow-listed; unknown tools are rejected.
- **Input validation:** empty and oversized prompts are rejected.
- **Error handling:** API, tool, and step-limit failures produce useful messages.
- **Simple UI:** Streamlit chat interface with conversation history and a clear button.
- **Tests:** unit tests cover normal cases and invalid calculator input.

## Architecture

```text
User
  |
  v
Streamlit Chat UI (app.py)
  |
  v
SingleAgent (src/agent.py)
  |
  +---- Gemini model decides whether a tool is needed
  |
  +---- Tool call --> allow-listed Python function (src/tools.py)
  |                       |
  |                       v
  |                 Tool result returned to model
  |
  v
Final answer shown in the chat UI
```

This is a **single-agent** design. The tools are functions called by the one agent; they are not separate agents.

## Setup

### 1. Requirements

- Python 3.10 or newer
- A Google Gemini API key

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure the API key

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder with your own key:

```env
GOOGLE_API_KEY=your_actual_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not share or commit `.env`. The `.gitignore` file excludes it.

### 5. Run the application

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## Example prompts

- `Calculate (125 * 8) / 5.`
- `What is the current date and time?`
- `Count the words in: Tool calling lets an agent use external functions.`
- `First calculate 45 * 12, then explain the result.`

The agent chooses whether to call a tool based on the request. For prompts that do not require a tool, it can answer directly.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests for deterministic Python tools do not require an API key or an internet connection.

## Project structure

```text
week3_single_agent_with_tools/
├── app.py
├── src/
│   ├── __init__.py
│   ├── agent.py
│   └── tools.py
├── tests/
│   └── test_tools.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Security and reliability notes

- The calculator parses a restricted arithmetic syntax with Python's AST. It does not use `eval()` or execute arbitrary Python code.
- Only the three declared tool functions can be called.
- The agent has a maximum of six model/tool cycles per request to avoid an unbounded loop.
- API keys are loaded from environment variables and are not hard-coded.
- Tool errors are returned as results instead of crashing the application.

## Limitations

- The model requires an internet connection and a valid Gemini API key.
- The agent uses only the three tools listed above; it does not browse the web or access local files.
- The date/time tool uses the machine's local timezone.
- Model output and tool selection can vary between runs.

## Submission checklist

- [ ] Add a valid API key to local `.env` (do not include `.env` in the ZIP).
- [ ] Install dependencies.
- [ ] Run the unit tests.
- [ ] Launch the Streamlit app.
- [ ] Try each of the three tools from the chat UI.
- [ ] Capture screenshots of successful tool calls if the internship portal requests evidence.
- [ ] Submit the ZIP and any separately requested screenshots or repository URL.
