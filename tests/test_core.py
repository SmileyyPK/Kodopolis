import json
import time
import urllib.error
import urllib.request

import pytest

from kodopolis.analyze import FileStat, RepoStats
from kodopolis.core import Core, Monitor, Settings, bounding_box, monitor_choices, pick_monitors
from kodopolis.github import GitHubError, RepoInfo


def info(name):
    return RepoInfo(name, f"ktos/{name}", "", "main", "Python", 0, 10, False, False, "t", "")


def wait(core, timeout=5):
    end = time.time() + timeout
    while time.time() < end and (core.status.busy or core._worker and core._worker.is_alive()):
        time.sleep(0.02)


def make_core(tmp_path, lister=None, analyzer=None):
    lister = lister or (lambda user, token, forks: [info("a"), info("b"), info("zepsute")])

    def default_analyzer(i, cache):
        if i.name == "zepsute":
            raise RuntimeError("nie da się sklonować")
        return RepoStats(i.name, [FileStat("x.py", 10, 1)])
    return Core(tmp_path / "data", tmp_path / "cache", lister=lister, analyzer=analyzer or default_analyzer)


def test_settings_validation(tmp_path):
    path = tmp_path / "s.json"
    path.write_text(json.dumps({"user": "ktos", "style": "kosmos", "fps": "60", "max_repos": 50, "token": "t"}))
    s = Settings.load(path)
    assert s.user == "ktos" and s.style == "noc" and s.fps == 30 and s.max_repos == 50
    assert "token" not in s.public()


def test_refresh_builds_city_and_survives_broken_repo(tmp_path):
    core = make_core(tmp_path)
    core.update(user="ktos")
    wait(core)
    assert core.city["user"] == "ktos" and [d["name"] for d in core.city["districts"]] == ["a", "b"]
    assert "zepsute" in core.status.text and not core.status.error
    again = make_core(tmp_path)  # miasto i ustawienia wczytane z dysku
    assert again.settings.user == "ktos" and again.city["user"] == "ktos"


def test_refresh_error(tmp_path):
    def lister(*_):
        raise GitHubError("Nie ma takiego użytkownika na GitHubie.")
    core = make_core(tmp_path, lister=lister)
    core.update(user="nikt")
    wait(core)
    assert core.status.error.startswith("Nie ma") and core.city is None


def test_max_repos(tmp_path):
    core = make_core(tmp_path, lister=lambda *_: [info(f"r{i}") for i in range(30)],
                     analyzer=lambda i, c: RepoStats(i.name, [FileStat("x", 1, 0)]))
    core.update(user="ktos", max_repos=10)
    wait(core)
    assert len(core.city["districts"]) == 10


def get(url):
    with urllib.request.urlopen(url, timeout=5) as r:
        return r.status, r.headers.get("Content-Type"), r.read()


def post(url, body):
    request = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as error:
        return error.code


def test_server(tmp_path):
    core = make_core(tmp_path)
    base = core.start_server()
    try:
        status, kind, body = get(base)
        assert status == 200 and b"Kodopolis" in body
        assert get(base + "city.js")[1] == "text/javascript"
        state = json.loads(get(base + "api/state")[2])
        assert state["settings"]["user"] == "" and "token" not in state["settings"]
        with pytest.raises(urllib.error.HTTPError):
            get(base + "../core.py")
        with pytest.raises(urllib.error.HTTPError):
            get(base + "%2e%2e/core.py")
        assert post(base + "api/set", {"k": "zly", "field": "user", "value": "ktos"}) == 403
        assert post(base + "api/set", {"k": core.secret, "field": "user", "value": "zła nazwa"}) == 422
        assert post(base + "api/set", {"k": core.secret, "field": "token", "value": "abc"}) == 200
        assert core.settings.token == "abc"
        assert post(base + "api/set", {"k": core.secret, "field": "user", "value": "@ktos"}) == 200
        wait(core)
        assert core.settings.user == "ktos" and core.city is not None
        assert json.loads(get(base + "api/city")[2])["user"] == "ktos"
    finally:
        core.stop()


def test_update_check_keeps_release_and_notice(tmp_path, monkeypatch):
    from kodopolis import core as core_module
    from kodopolis.updates import Release

    found = Release("9.0.0", "https://p", "https://d")
    monkeypatch.setattr(core_module.updates, "check_in_background",
                        lambda repo, app, current, on_result, **kw: on_result(found, None))
    core = core_module.Core(tmp_path / "data", tmp_path / "cache")
    changes = []
    core.listeners.append(lambda: changes.append(1))
    core.check_updates()
    assert core.update_release is found
    assert "9.0.0" in core.update_notice[0]
    assert changes
    core.update_notice = None
    core.check_updates()  # ta sama wersja w tle: bez drugiego komunikatu
    assert core.update_notice is None


def test_manual_update_check_reports_up_to_date(tmp_path, monkeypatch):
    from kodopolis import core as core_module

    monkeypatch.setattr(core_module.updates, "check_in_background",
                        lambda repo, app, current, on_result, **kw: on_result(None, None))
    core = core_module.Core(tmp_path / "data", tmp_path / "cache")
    core.check_updates(manual=True)
    assert core.update_release is None
    assert "latest version" in core.update_notice[1]


LEFT = Monitor("\\\\.\\DISPLAY2", "Monitor 2", -1920, 0, 1920, 1080)
MAIN = Monitor("\\\\.\\DISPLAY1", "Monitor 1", 0, 0, 2560, 1440, primary=True)


def test_pick_monitors():
    screens = [MAIN, LEFT]
    assert pick_monitors(screens, "main") == [MAIN]
    assert pick_monitors(screens, LEFT.id) == [LEFT]
    assert pick_monitors(screens, "all") == screens
    assert pick_monitors(screens, "\\\\.\\DISPLAY9") == [MAIN]  # odłączony monitor → główny
    assert pick_monitors([LEFT], "main") == [LEFT]  # bez oznaczonego głównego → pierwszy
    assert pick_monitors([], "all") == []


def test_bounding_box_spans_monitors_left_of_main():
    assert bounding_box([MAIN]) == (0, 0, 2560, 1440)
    assert bounding_box([MAIN, LEFT]) == (-1920, 0, 4480, 1440)


def test_monitor_choices_labels():
    twin = Monitor("b", "DELL", 1920, 0, 1920, 1080)
    options = monitor_choices([Monitor("a", "DELL", 0, 0, 1920, 1080, primary=True), twin])
    assert list(options) == ["main", "a", "b", "all"]
    assert options["a"] == "DELL (1920×1080, main)" and options["b"] == "DELL (1920×1080)"
    assert options["main"] == "Main display" and options["all"] == "All displays"
    same = monitor_choices([Monitor("a", "DELL", 0, 0, 1920, 1080), Monitor("b", "DELL", 1920, 0, 1920, 1080)])
    assert same["b"].endswith("#2")


def test_monitor_setting_saved(tmp_path):
    path = tmp_path / "s.json"
    s = Settings(monitor="\\\\.\\DISPLAY2")
    s.save(path)
    assert Settings.load(path).monitor == "\\\\.\\DISPLAY2"
    assert Settings.load(tmp_path / "brak.json").monitor == "main"
