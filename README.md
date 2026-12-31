
# Single Agent Creation with Tools — Week 3

A small, runnable single-agent application built with Python, Google Gemini, and Streamlit. The agent decides when to call a tool, receives the tool result, and then produces a user-facing answer.

## Features

- **One agent:** A single Gemini-powered agent handles user requests.
- **Tool calling:** The agent can call three Python tools:
  1. `calculator` — safe arithmetic with parentheses.
  2. `get_current_datetime` — current local date and time.
  3. `count_words` — counts whitespace-separated words.
- **Controlled execution:** Tool names are allow-listed; unknown tools are rejected.
- **Input validation:** Empty and oversized prompts are rejected.
- **Security:** Restricted calculator operations, numeric limits, and expression complexity checks.
- **Error handling:** API errors are handled with user-friendly messages; tool and step-limit failures are handled safely.
- **Conversation memory:** Previous chat messages are passed to Gemini as context, allowing the agent to remember earlier conversation details.
- **Simple UI:** Streamlit chat interface with conversation history and a clear button.
- **Tests:** 10 unit tests cover normal operations and invalid calculator inputs.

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
  +---- Previous conversation history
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
- `My name is Prasanna.`
- `What is my name?`

The agent chooses whether to call a tool based on the request. For prompts that do not require a tool, it can answer directly.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests for deterministic Python tools do not require an API key or an internet connection.

### Latest test results

All 10 unit tests passed successfully.

- Calculator: 7 tests
- Word counter: 2 tests
- Date and time: 1 test

Additional validation:

- `python -m compileall -q .` — successful.
- `python -m pip check` — no broken requirements found.
- Streamlit application — launched and tested successfully.
- Conversation memory — tested successfully with previous-message context.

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
- Calculator rejects Boolean values, excessively large numbers, and overly complex expressions.
- The calculator limits expression length and exponent magnitude.
- The agent has a maximum of six model/tool cycles per request to avoid an unbounded loop.
- API keys are loaded from environment variables and are not hard-coded.
- API errors are handled without displaying raw exception details to the user.
- Tool errors are returned as results instead of crashing the application.
- Conversation history passes up to the previous 20 messages as context to Gemini.

## Limitations

- The model requires an internet connection and a valid Gemini API key.
- The agent uses only the three tools listed above; it does not browse the web or access local files.
- The date/time tool uses the machine's local timezone.
- Conversation history is maintained within the current Streamlit session.
- Model output and tool selection can vary between runs.

## Submission checklist

- [ ] Add a valid API key to local `.env` (do not include `.env` in the ZIP).
- [ ] Install dependencies.
- [ ] Run the unit tests.
- [ ] Launch the Streamlit app.
- [ ] Try each of the three tools from the chat UI.
- [ ] Test conversation memory.
- [ ] Verify that `.env` and virtual environment folders are not committed.
- [ ] Submit the GitHub repository URL.
