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

.\venv\Scripts\python.exe -m streamlit run .\app.py
```

The app opens at `http://127.0.0.1:8501`.

## Project layout

```text
kartify_demo/
├── .git/                 # Git history and GitHub connection
├── venv/                 # Python virtual environment
├── .venv-temp/           # Temporary environment files
├── __pycache__/          # Automatically generated Python cache
├── app.py                # Main Streamlit application
├── requirements.txt      # Required Python packages
├── Dockerfile            # Container configuration
├── kartify.db            # Local SQLite database
├── README.md             # Project documentation
└── .gitignore            # Files excluded from Git
```

### Folder and file notes

- `.git/` stores Git history and the connection to GitHub. Do not edit it manually.
- `venv/` contains the Python environment used by Kartify.
- `.venv-temp/` contains temporary environment files and is not needed for normal development.
- `__pycache__/` contains automatically generated Python cache files.
- `app.py` contains the application code.
- `requirements.txt` lists the Python dependencies.
- `Dockerfile` describes how to run the app in Docker.
- `kartify.db` is the local SQLite database.
- `README.md` contains setup and usage instructions.
- `.gitignore` prevents environments, caches, secrets, and generated files from being uploaded.

Course materials are stored separately in the workspace's `learning/` folder, and old files are stored in `archive/`.

## Run the project

```powershell
cd "C:\Users\dassa\GenAI_GreatLearning_JHU\projects\kartify_demo"
.\venv\Scripts\Activate.ps1
python -m streamlit run app.py
```
