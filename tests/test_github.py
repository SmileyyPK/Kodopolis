import io
import json
import urllib.error

import pytest

from kodopolis.github import GitHubError, list_repos, valid_login


class Response(io.BytesIO):
    headers: dict = {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def repo(name, **extra):
    data = {"name": name, "full_name": f"ktos/{name}", "clone_url": f"https://github.com/ktos/{name}.git",
            "default_branch": "main", "language": "Python", "stargazers_count": 3, "size": 120, "fork": False,
            "archived": False, "pushed_at": "2026-12-01T10:00:00Z", "description": "", "private": False}
    data.update(extra)
    return data


def test_valid_login():
    assert valid_login("SmileyyPK") and valid_login("a-b") and not valid_login("-zly") and not valid_login("a b")


def test_lists_repos_with_paging_and_filters():
    pages = {1: [repo(f"r{i}") for i in range(100)], 2: [repo("fork", fork=True), repo("pusty", size=0), repo("ok")]}
    seen = []

    def opener(request, timeout):
        seen.append(request)
        page = int(request.full_url.split("&page=")[1].split("&")[0])
        return Response(json.dumps(pages.get(page, [])).encode())

    repos = list_repos("@ktos", token="abc", opener=opener)
    assert [r.name for r in repos][-1] == "ok" and len(repos) == 101
    assert seen[0].get_header("Authorization") == "Bearer abc"
    assert len(list_repos("ktos", include_forks=True, opener=opener)) == 102


@pytest.mark.parametrize("code,text", [(404, "no such user"), (403, "limiting"), (401, "token")])
def test_errors_are_explained(code, text):
    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, code, "err", {"X-RateLimit-Reset": "0"}, None)
    with pytest.raises(GitHubError, match=text):
        list_repos("ktos", opener=opener)


def test_errors_in_polish():
    from kodopolis.i18n import set_language

    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 404, "err", {}, None)
    set_language("pl")
    with pytest.raises(GitHubError, match="Nie ma takiego"):
        list_repos("ktos", opener=opener)


def test_rejects_bad_login():
    with pytest.raises(GitHubError):
        list_repos("../etc/passwd")
