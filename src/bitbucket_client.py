import os
import requests

BITBUCKET_API = "https://api.bitbucket.org/2.0"


class BitbucketClient:
    """
    Wraps the Bitbucket REST API v2.
    Auth: Bearer token via BITBUCKET_API_TOKEN (Atlassian API token).
    Falls back to Basic Auth via BITBUCKET_USERNAME + BITBUCKET_APP_PASSWORD
    if no API token is set (legacy support).
    """

    def __init__(self, api_token=None, username=None, app_password=None, repo_slug=None):
        # Prefer the new Atlassian API token; fall back to legacy App Password.
        self.api_token = (api_token if api_token is not None else os.getenv("BITBUCKET_API_TOKEN", "")).strip()
        self.username = (username if username is not None else os.getenv("BITBUCKET_USERNAME", "")).strip()
        self.app_password = (app_password if app_password is not None else os.getenv("BITBUCKET_APP_PASSWORD", "")).strip()

        # Build a requests Session with the appropriate auth.
        self.session = requests.Session()

        if self.api_token and self.username:
            # New method: Basic Auth with email/username + API token
            self.session.auth = (self.username, self.api_token)
        elif self.username and self.app_password:
            # Legacy method: Basic Auth (App Password — deprecated June 2026)
            self.session.auth = (self.username, self.app_password)
        else:
            raise ValueError(
                "Authentication not configured. "
                "Set BITBUCKET_USERNAME + BITBUCKET_API_TOKEN (recommended) "
                "or BITBUCKET_USERNAME + BITBUCKET_APP_PASSWORD (legacy)."
            )

        self.workspace = None
        self.repo_slug = None

        if repo_slug:
            self.set_repo(repo_slug)

    # ------------------------------------------------------------------ #
    # Repo
    # ------------------------------------------------------------------ #

    def set_repo(self, repo_slug):
        """
        Set the target repo. Accepts 'workspace/repo' format.
        """
        parts = repo_slug.strip("/").split("/")
        if len(parts) != 2:
            raise ValueError(f"repo_slug must be 'workspace/repo', got: {repo_slug}")
        self.workspace, self.repo_slug = parts

    def _base_url(self):
        if not self.workspace or not self.repo_slug:
            raise ValueError("Repository not set. Call set_repo() first.")
        return f"{BITBUCKET_API}/repositories/{self.workspace}/{self.repo_slug}"

    # ------------------------------------------------------------------ #
    # Pull Requests
    # ------------------------------------------------------------------ #

    def get_open_prs(self):
        """
        Returns a list of open Pull Request dicts.
        Handles Bitbucket pagination automatically.
        """
        url = f"{self._base_url()}/pullrequests"
        params = {"state": "OPEN", "pagelen": 50}
        prs = []

        while url:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            prs.extend(data.get("values", []))
            url = data.get("next")    # next page URL or None
            params = {}               # params already encoded in `next` URL

        return prs

    def get_pr_diff(self, pr_id):
        """
        Fetches the unified diff of a Pull Request.
        """
        url = f"{self._base_url()}/pullrequests/{pr_id}/diff"
        response = self.session.get(url)
        response.raise_for_status()
        return response.text

    def post_comment(self, pr_id, body):
        """
        Posts a general comment on the Pull Request.
        """
        url = f"{self._base_url()}/pullrequests/{pr_id}/comments"
        payload = {"content": {"raw": body}}
        response = self.session.post(url, json=payload)
        response.raise_for_status()

    def has_bot_commented(self, pr_id, bot_signature="## 🤖 AI Code Review"):
        """
        Returns True if the bot has already commented on this PR
        (prevents duplicate reviews).
        """
        url = f"{self._base_url()}/pullrequests/{pr_id}/comments"
        params = {"pagelen": 100}

        while url:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            for comment in data.get("values", []):
                raw_text = comment.get("content", {}).get("raw", "")
                if bot_signature in raw_text:
                    return True
            url = data.get("next")
            params = {}

        return False
