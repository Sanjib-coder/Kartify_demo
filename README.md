# Kartify Customer Support

A small Streamlit application using LangChain/LangGraph and an OpenAI-compatible API.

## Run locally

From the project root in PowerShell:

```powershell
$env:CODEX_LEARNER_KEY = "your-great-learning-key"
$env:OPENAI_API_BASE = "https://aibe.mygreatlearning.com/openai/v1"
$env:HTTP_PROXY = ""
$env:HTTPS_PROXY = ""
$env:ALL_PROXY = ""

.\venv\Scripts\streamlit.exe run .\app.py
```

The app opens at `http://127.0.0.1:8501`.

## Project layout

```text
app.py             # Streamlit application
requirements.txt   # Python dependencies
Dockerfile         # Container configuration
kartify.db         # Local application database
course_materials/  # Course exercises and learning materials
archive/           # Older logs and reference files
docs/              # Local notes and command references
```

Virtual environments, secrets, generated files, and local course materials are excluded from Git.
