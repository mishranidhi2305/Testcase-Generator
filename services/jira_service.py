import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
import os
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()

# =====================================================
# ENV VARIABLES
# =====================================================

JIRA_SERVER = os.getenv("JIRA_SERVER")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

# =====================================================
# RECURSIVE TEXT EXTRACTOR
# =====================================================

def extract_text(content):

    text = ""

    if isinstance(content, list):

        for item in content:
            text += extract_text(item)

    elif isinstance(content, dict):

        if "text" in content:
            text += content["text"] + " "

        if "content" in content:
            text += extract_text(content["content"])

        if content.get("type") in [
            "paragraph",
            "heading",
            "bulletList",
            "orderedList",
            "listItem"
        ]:
            text += "\n"

    return text


# =====================================================
# FETCH JIRA ISSUE
# =====================================================

def get_jira_issue(issue_key):

    # Normalize JIRA server value: allow either a base URL or a URL that already
    # contains an API path. If the env var contains an API path, strip it to get
    # the base origin so we can construct a proper issue endpoint below.
    if "/rest/api" in (JIRA_SERVER or ""):
        base = JIRA_SERVER.split("/rest/api")[0]
    else:
        base = JIRA_SERVER

    # Request the fields we need explicitly to ensure description is returned.
    url = f"{base}/rest/api/3/issue/{issue_key}?fields=summary,description"

    auth = HTTPBasicAuth(
        JIRA_EMAIL,
        JIRA_API_TOKEN
    )

    headers = {
        "Accept": "application/json"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            auth=auth,
            verify=False
        )

        response.raise_for_status()

        data = response.json()

        fields = data.get("fields", {})

        summary = fields.get("summary", "")

        description_data = fields.get("description", "")

        description = ""

        if isinstance(description_data, dict):

            description = extract_text(
                description_data.get("content", [])
            )

        else:

            description = str(description_data)

        return {
            "summary": str(summary),
            "description": description.strip()
        }

    except Exception as e:

        return {
            "error": str(e)
        }