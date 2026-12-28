import pytest

from github_client.http import ConnectionError, Session
from scripts.configure_github_webhook import configure
from scripts.configure_onedrive_subscription import bootstrap


def test_github_session_rejects_non_https_urls():
    session = Session()
    with pytest.raises(ConnectionError, match="HTTPS"):
        session.request(method="GET", url="http://api.github.com/repos/octocat/demo")
    with pytest.raises(ConnectionError, match="HTTPS"):
        session.request(method="GET", url="file:///etc/passwd")


def test_webhook_configure_rejects_unsafe_repo_and_url():
    with pytest.raises(RuntimeError, match="owner/name"):
        configure("not a repo", "https://example.com/hook", "token", "secret")
    with pytest.raises(RuntimeError, match="HTTPS"):
        configure("owner/repo", "http://example.com/hook", "token", "secret")


def test_onedrive_bootstrap_rejects_non_https_and_userinfo():
    with pytest.raises(RuntimeError, match="HTTPS"):
        bootstrap("http://gateway.example.com/api", "function-key")
    with pytest.raises(RuntimeError, match="HTTPS"):
        bootstrap("https://user:pass@gateway.example.com/api", "function-key")
