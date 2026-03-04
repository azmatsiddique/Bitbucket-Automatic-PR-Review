"""
Unit smoke-tests for BitbucketClient.
All HTTP calls are mocked — no real network access required.
Run with: python -m pytest tests/test_bitbucket_client.py -v
"""

import json
import os
import unittest
from unittest.mock import patch, MagicMock

# Set required env vars before importing the client
os.environ.setdefault("BITBUCKET_USERNAME", "testuser")
os.environ.setdefault("BITBUCKET_APP_PASSWORD", "testpassword")

from src.bitbucket_client import BitbucketClient


def _mock_response(json_data=None, text_data="", status_code=200):
    """Helper to build a mock requests.Response."""
    mock = MagicMock()
    mock.status_code = status_code
    mock.text = text_data
    mock.json.return_value = json_data or {}
    mock.raise_for_status = MagicMock()
    return mock


class TestBitbucketClientInit(unittest.TestCase):
    def test_raises_without_any_credentials(self):
        with self.assertRaises(ValueError):
            BitbucketClient(api_token="", username="", app_password="")

    def test_works_with_api_token_only(self):
        client = BitbucketClient(api_token="test_token", username="user@test.com", app_password="")
        self.assertEqual(client.api_token, "test_token")

    def test_works_with_legacy_basic_auth(self):
        client = BitbucketClient(api_token="", username="user", app_password="pw")
        self.assertEqual(client.username, "user")

    def test_set_repo_parses_workspace_and_slug(self):
        client = BitbucketClient(api_token="tok")
        client.set_repo("myworkspace/myrepo")
        self.assertEqual(client.workspace, "myworkspace")
        self.assertEqual(client.repo_slug, "myrepo")

    def test_set_repo_invalid_format_raises(self):
        client = BitbucketClient(api_token="tok")
        with self.assertRaises(ValueError):
            client.set_repo("noslash")


class TestGetOpenPRs(unittest.TestCase):
    def _client(self):
        c = BitbucketClient(api_token="tok")
        c.set_repo("ws/repo")
        return c

    def test_returns_prs(self):
        client = self._client()
        client.session.get = MagicMock(return_value=_mock_response(
            json_data={"values": [{"id": 1, "title": "Fix bug"}], "next": None}
        ))
        prs = client.get_open_prs()
        self.assertEqual(len(prs), 1)
        self.assertEqual(prs[0]["id"], 1)

    def test_handles_pagination(self):
        client = self._client()
        page1 = _mock_response(json_data={"values": [{"id": 1}], "next": "https://api.bitbucket.org/2.0/page2"})
        page2 = _mock_response(json_data={"values": [{"id": 2}], "next": None})
        client.session.get = MagicMock(side_effect=[page1, page2])
        prs = client.get_open_prs()
        self.assertEqual(len(prs), 2)


class TestGetPRDiff(unittest.TestCase):
    def _client(self):
        c = BitbucketClient(api_token="tok")
        c.set_repo("ws/repo")
        return c

    def test_returns_diff_text(self):
        client = self._client()
        client.session.get = MagicMock(return_value=_mock_response(text_data="--- a/foo.py\n+++ b/foo.py\n"))
        diff = client.get_pr_diff(42)
        self.assertIn("foo.py", diff)


class TestPostComment(unittest.TestCase):
    def _client(self):
        c = BitbucketClient(api_token="tok")
        c.set_repo("ws/repo")
        return c

    def test_posts_comment(self):
        client = self._client()
        client.session.post = MagicMock(return_value=_mock_response(status_code=201))
        client.post_comment(1, "Great PR!")
        client.session.post.assert_called_once()
        call_kwargs = client.session.post.call_args[1]
        self.assertEqual(call_kwargs["json"]["content"]["raw"], "Great PR!")


class TestHasBotCommented(unittest.TestCase):
    def _client(self):
        c = BitbucketClient(api_token="tok")
        c.set_repo("ws/repo")
        return c

    def test_detects_bot_comment(self):
        client = self._client()
        client.session.get = MagicMock(return_value=_mock_response(json_data={
            "values": [{"content": {"raw": "## 🤖 AI Code Review\nLooks good!"}}],
            "next": None
        }))
        self.assertTrue(client.has_bot_commented(1))

    def test_no_bot_comment(self):
        client = self._client()
        client.session.get = MagicMock(return_value=_mock_response(json_data={
            "values": [{"content": {"raw": "Just a human comment"}}],
            "next": None
        }))
        self.assertFalse(client.has_bot_commented(1))


if __name__ == "__main__":
    unittest.main()
