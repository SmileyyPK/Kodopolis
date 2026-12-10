from dulwich import porcelain
from dulwich.repo import Repo

from kodopolis.analyze import count_lines, counted, stats_from_repo


def test_counted():
    assert counted("src/app.py") and counted("README.md")
    assert not counted("node_modules/x/index.js") and not counted("web/vendor/three.min.js")
    assert not counted("package-lock.json") and not counted("a/b/logo.svg")


def test_count_lines():
    assert count_lines(b"") == 0 and count_lines(b"a") == 1 and count_lines(b"a\nb\n") == 2
    assert count_lines(b"x\0y") is None
    assert count_lines(b"x" * 3_000_000) is None


def commit(repo_dir, files, message):
    for name, text in files.items():
        path = repo_dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        porcelain.add(str(repo_dir), [str(path)])
    porcelain.commit(str(repo_dir), message=message.encode(), author=b"Test <t@t>", committer=b"Test <t@t>")


def test_lines_and_change_frequency(tmp_path):
    porcelain.init(str(tmp_path))
    commit(tmp_path, {"main.py": "a\nb\n", "lib/util.py": "x\n", "node_modules/dep.js": "z\n"}, "start")
    commit(tmp_path, {"main.py": "a\nb\nc\n"}, "zmiana 1")
    commit(tmp_path, {"main.py": "a\nb\nc\nd\n", "lib/util.py": "x\ny\n"}, "zmiana 2")
    (tmp_path / "logo.bin").write_bytes(b"\0\1\2")
    porcelain.add(str(tmp_path), [str(tmp_path / "logo.bin")])
    porcelain.commit(str(tmp_path), message=b"obrazek", author=b"T <t@t>", committer=b"T <t@t>")
    repo = Repo(str(tmp_path))
    files, commits = stats_from_repo(repo)
    repo.close()
    by_path = {f.path: f for f in files}
    assert commits == 4
    assert set(by_path) == {"main.py", "lib/util.py"}  # bez zależności i plików binarnych
    assert (by_path["main.py"].lines, by_path["main.py"].changes) == (4, 3)
    assert (by_path["lib/util.py"].lines, by_path["lib/util.py"].changes) == (2, 2)


def test_empty_repo(tmp_path):
    porcelain.init(str(tmp_path))
    repo = Repo(str(tmp_path))
    assert stats_from_repo(repo) == ([], 0)
    repo.close()
