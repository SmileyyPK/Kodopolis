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

API = "https://api.github.com"
USER_AGENT = "Kodopolis"
LOGIN_PATTERN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")


class GitHubError(Exception):
    """Błąd z czytelnym opisem po polsku (pokazywany w menu)."""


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
            raise GitHubError("Nie ma takiego użytkownika na GitHubie.") from error
        if error.code in (401,):
            raise GitHubError("Token GitHub jest nieprawidłowy albo wygasł.") from error
        if error.code in (403, 429):
            reset = error.headers.get("X-RateLimit-Reset") if error.headers else None
            when = ""
            if reset and reset.isdigit():
                minutes = max(1, round((int(reset) - time.time()) / 60))
                when = f" Spróbuj za ok. {minutes} min"
            raise GitHubError(f"GitHub chwilowo ograniczył liczbę zapytań.{when} albo dodaj token w menu.") from error
        raise GitHubError(f"GitHub odpowiedział błędem {error.code}.") from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise GitHubError("Brak połączenia z GitHubem. Sprawdź internet.") from error


def list_repos(login: str, token: Optional[str] = None, include_forks: bool = False,
               opener: Callable = urllib.request.urlopen) -> list[RepoInfo]:
    """Publiczne repozytoria użytkownika (albo organizacji), od ostatnio zmienianych."""
    login = login.strip().lstrip("@")
    if not valid_login(login):
        raise GitHubError("To nie wygląda jak nazwa użytkownika GitHub.")
    repos: list[RepoInfo] = []
    for page in range(1, 11):  # do 1000 repozytoriów
        data, _ = _get(f"{API}/users/{login}/repos?per_page=100&page={page}&type=owner&sort=pushed", token, opener)
        if not isinstance(data, list):
            raise GitHubError("Nieoczekiwana odpowiedź GitHuba.")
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
