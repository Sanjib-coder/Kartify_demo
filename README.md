# Kartify Customer Support

A small Streamlit application using LangChain/LangGraph through the Great Learning API proxy.

## Run locally

From the project root in PowerShell:

```powershell
$env:CODEX_LEARNER_KEY = "your-great-learning-key"
$env:HTTP_PROXY = ""
$env:HTTPS_PROXY = ""
$env:ALL_PROXY = ""

.\venv\Scripts\python.exe -m streamlit run .\app.py
```

The app opens at `http://127.0.0.1:8501`.

The application intentionally supports only `CODEX_LEARNER_KEY` and the Great Learning API proxy. It does not fall back to the paid OpenAI API.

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

## Agent operating playbook

The agent is treated like a new support hire:

1. **Problem framing** — Its job is to answer questions about existing orders.
2. **Environment** — It can read the selected customer and order from the app and use one read-only order lookup tool. It cannot edit orders, issue refunds, or access unrelated records.
3. **Architecture** — It confirms the IDs, looks up the order, checks the returned IDs, and then drafts a concise answer from the database.
4. **Evaluation** — A reply is acceptable only when it is supported by the lookup result, answers the customer’s question, and clearly states missing information.
5. **Guardrails** — It must not invent delivery, tracking, payment, refund, or account details, and must escalate requests outside order support.
6. **Deployment** — Customers reach it through the Streamlit web application.
7. **Monitoring** — Review sample conversations regularly for incorrect order details, hallucinations, missing escalation, and unclear wording.
8. **Improvement** — Update the playbook, database fields, and evaluation examples when recurring issues are found; test the agent again before deployment.

The current seed record is customer `C1010`, order `O76674`, a Coffee Maker order shipped by FedEx.

## Retrieval-Augmented Generation (RAG)

Kartify uses two different retrieval paths:

- `get_order_details` reads the selected customer’s live order from SQLite.
- `search_kartify_policies` retrieves relevant delivery or return-policy text from the embedded `knowledge_documents` table.

The RAG flow stores policy text and its embedding vector in SQLite. NumPy compares the question vector with the stored vectors using cosine similarity. The most relevant policy text is then provided to the language model as context. RAG is used for general policy questions; it is not used to guess order-specific details.

The starter policy documents are created by `rag.py` when the app starts. Add new policy documents there, or replace this starter data with an approved document-ingestion process as the knowledge base grows.
