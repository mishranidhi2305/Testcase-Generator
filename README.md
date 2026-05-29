# AI Test Case Genie

AI Test Case Genie generates test cases from Jira issues using an LLM backend and Streamlit UI.

**Features**
- Fetch Jira issue summary and description
- Generate structured test cases via an LLM
- Export generated test cases to Excel

**Requirements**
- Python 3.10+
- See `requirements.txt` for dependencies

**Environment**
Create a `.env` file from the example `.env.example` and DO NOT commit your real `.env` to the repository.

Required environment variables (see `.env.example`):
- `OLLAMA_API_KEY` — API key for the LLM service
- `OLLAMA_MODEL` — model name to use (optional)
- `OLLAMA_HOST` — host for the LLM API (optional)
- `JIRA_SERVER` — Jira server base URL
- `JIRA_EMAIL` — Jira account email
- `JIRA_API_TOKEN` — Jira API token

**Setup**
1. Create and activate a virtual environment:

```powershell
python -m venv venv
& venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Copy the env example and populate values:

```powershell
copy .env.example .env
# then edit .env to add real values (do NOT commit .env)
```

**Run**
Start the Streamlit app:

```powershell
streamlit run app.py
```

Open the UI in your browser (Streamlit will provide the local URL).

**Security**
- Never commit `.env` or other secrets to source control. If secrets were accidentally pushed, rotate/revoke them immediately.

**Recommendation before pushing**
- Add `venv/`, `outputs/`, and other local files to `.gitignore`.
- Rename `readme.txt` to `app.py` if that file is application code; keep a short `README.md` for project docs.
- Add a LICENSE file and a proper `README.md` description if this will be public.

**Contributing**
PRs are welcome — please open issues for bugs or feature requests.
