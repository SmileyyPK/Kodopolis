"""Lista publicznych repozytoriów użytkownika z API GitHuba.

Bez tokenu GitHub pozwala na 60 zapytań na godzinę z jednego adresu IP, więc z API pobieramy
tylko listę repozytoriów (1 zapytanie na 100 repozytoriów). Kod i historię pobiera analyze.py
przez zwykłe klonowanie, które nie zużywa tego limitu.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable, Optional

from .i18n import t

API = "https://api.github.com"
USER_AGENT = "Kodopolis"
LOGIN_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")


class GitHubError(Exception):
    """Błąd z czytelnym opisem (w języku aplikacji) (pokazywany w menu)."""


@dataclass(frozen=True)
class RepoInfo:
    name: str
    full_name: str
    clone_url: str
    default_branch: str
    language: Optional[str]
    stars: int
    size_kb: int
    fork: bool
    archived: bool
    pushed_at: str
    description: str


def valid_login(login: str) -> bool:
    return bool(LOGIN_PATTERN.match(login))


def _get(url: str, token: Optional[str], opener: Callable = urllib.request.urlopen):
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    try:
        with opener(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8")), dict(response.headers)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise GitHubError(t("gh.no_user")) from error
        if error.code in (401,):
            raise GitHubError(t("gh.bad_token")) from error
        if error.code in (403, 429):
            reset = error.headers.get("X-RateLimit-Reset") if error.headers else None
            when = ""
            if reset and reset.isdigit():
                minutes = max(1, round((int(reset) - time.time()) / 60))
                when = t("gh.retry_in", minutes=minutes)
            raise GitHubError(t("gh.rate_limited", when=when)) from error
        raise GitHubError(t("gh.http_error", code=error.code)) from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise GitHubError(t("gh.offline")) from error


def list_repos(login: str, token: Optional[str] = None, include_forks: bool = False,
               opener: Callable = urllib.request.urlopen) -> list[RepoInfo]:
    """Publiczne repozytoria użytkownika (albo organizacji), od ostatnio zmienianych."""
    login = login.strip().lstrip("@")
    if not valid_login(login):
        raise GitHubError(t("gh.invalid_login"))
    repos: list[RepoInfo] = []
    for page in range(1, 11):  # do 1000 repozytoriów
        data, _ = _get(f"{API}/users/{login}/repos?per_page=100&page={page}&type=owner&sort=pushed", token, opener)
        if not isinstance(data, list):
            raise GitHubError(t("gh.unexpected"))
        for item in data:
            if item.get("private"):
                continue
            info = RepoInfo(
                name=item["name"], full_name=item["full_name"], clone_url=item["clone_url"],
                default_branch=item.get("default_branch") or "main", language=item.get("language"),
                stars=int(item.get("stargazers_count") or 0), size_kb=int(item.get("size") or 0),
                fork=bool(item.get("fork")), archived=bool(item.get("archived")),
                pushed_at=item.get("pushed_at") or "", description=item.get("description") or "")
            if info.fork and not include_forks:
                continue
            if info.size_kb == 0:  # puste repozytorium – nie ma czego budować
                continue
            repos.append(info)
        if len(data) < 100:
            break
    return repos
