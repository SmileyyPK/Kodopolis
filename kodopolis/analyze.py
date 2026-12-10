"""Analiza repozytorium: ile linii ma każdy plik i jak często się zmieniał.

Repozytorium jest klonowane („bare”, bez rozpakowywania plików) do folderu pamięci podręcznej
przez dulwich – czystą implementację gita w Pythonie, więc nie trzeba mieć zainstalowanego gita.
Przy kolejnym odświeżeniu klon jest używany ponownie, jeśli w repozytorium nic się nie zmieniło.
"""

from __future__ import annotations

import json
import shutil
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Callable, Optional

MAX_FILE_BYTES = 2_000_000  # większe pliki to zwykle dane, nie kod
MAX_COMMITS = 3000  # tyle ostatnich commitów wystarcza, żeby ocenić, co jest „gorące”
MAX_FILES_PER_REPO = 400  # najwięcej budynków w jednej dzielnicy (największe pliki)
SHALLOW_ABOVE_KB = 250_000  # bardzo duże repozytoria: tylko ostatni stan, bez historii

SKIP_DIRS = {"node_modules", "vendor", "dist", "build", ".git", "__pycache__", ".venv", "venv", "env",
             "Pods", "DerivedData", "target", ".next", ".nuxt", "coverage", "bower_components", "third_party"}
SKIP_SUFFIXES = (".min.js", ".min.css", ".map", ".lock", ".svg", ".ttf", ".otf", ".woff", ".woff2", ".pbxproj",
                 ".xcscheme", ".storyboard", ".xib", ".ipynb", ".csv", ".tsv")
SKIP_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock", "Gemfile.lock",
              "composer.lock", "go.sum", ".DS_Store"}


@dataclass
class FileStat:
    path: str
    lines: int
    changes: int


@dataclass
class RepoStats:
    name: str
    files: list[FileStat] = field(default_factory=list)
    commits: int = 0
    language: Optional[str] = None
    stars: int = 0
    description: str = ""

    @property
    def lines(self) -> int:
        return sum(f.lines for f in self.files)


def counted(path: str) -> bool:
    """Czy plik liczymy jako kod (bez zależności, plików z kompilacji i danych binarnych)."""
    p = PurePosixPath(path)
    if any(part in SKIP_DIRS for part in p.parts[:-1]):
        return False
    name = p.name
    return name not in SKIP_NAMES and not name.lower().endswith(SKIP_SUFFIXES)


def count_lines(data: bytes) -> Optional[int]:
    """Liczba linii albo None dla plików binarnych i zbyt dużych."""
    if len(data) > MAX_FILE_BYTES or b"\0" in data[:8000]:
        return None
    if not data:
        return 0
    return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)


def _decode(path: bytes) -> str:
    return path.decode("utf-8", errors="replace")


def stats_from_repo(repo, max_commits: int = MAX_COMMITS) -> tuple[list[FileStat], int]:
    """Pliki z ostatniego stanu (HEAD) i liczba zmian każdego z nich w historii."""
    from dulwich.object_store import iter_tree_contents

    try:
        head = repo.head()
    except KeyError:
        return [], 0  # puste repozytorium
    store = repo.object_store
    tree = store[head].tree
    lines: dict[str, int] = {}
    for entry in iter_tree_contents(store, tree):
        if entry.mode is None or (entry.mode & 0o170000) != 0o100000:  # tylko zwykłe pliki
            continue
        path = _decode(entry.path)
        if not counted(path):
            continue
        try:
            count = count_lines(store[entry.sha].as_raw_string())
        except KeyError:  # brak obiektu (płytki klon) – pomijamy
            continue
        if count:
            lines[path] = count

    changes: Counter[str] = Counter()
    commits = 0
    try:
        for walk in repo.get_walker(include=[head], max_entries=max_commits):
            commits += 1
            try:
                entries = walk.changes()
            except KeyError:  # granica płytkiego klonu
                break
            for change in entries:
                for c in (change if isinstance(change, list) else [change]):
                    target = c.new if c.new is not None and c.new.path else c.old
                    if target is not None and target.path:
                        path = _decode(target.path)
                        if path in lines:
                            changes[path] += 1
    except KeyError:
        pass
    files = [FileStat(path, n, changes.get(path, 0)) for path, n in lines.items()]
    files.sort(key=lambda f: f.lines, reverse=True)
    return files[:MAX_FILES_PER_REPO], commits


def sync_clone(clone_url: str, folder: Path, pushed_at: str, shallow: bool = False):
    """Klon „bare” w pamięci podręcznej; pobierany od nowa tylko po zmianach w repozytorium."""
    from dulwich import porcelain
    from dulwich.repo import Repo

    marker = folder / "kodopolis.json"
    if folder.exists():
        try:
            if json.loads(marker.read_text(encoding="utf-8")).get("pushed_at") == pushed_at:
                return Repo(str(folder))
        except (OSError, ValueError):
            pass
        shutil.rmtree(folder, ignore_errors=True)
    folder.parent.mkdir(parents=True, exist_ok=True)
    repo = porcelain.clone(clone_url, str(folder), bare=True, checkout=False, depth=1 if shallow else None,
                           errstream=porcelain.NoneStream())
    marker.write_text(json.dumps({"pushed_at": pushed_at}), encoding="utf-8")
    return repo


def analyze_repo(info, cache: Path, progress: Optional[Callable[[str], None]] = None) -> RepoStats:
    """Klonuje (albo bierze z pamięci podręcznej) i liczy statystyki jednego repozytorium."""
    folder = cache / info.full_name.replace("/", "__")
    repo = sync_clone(info.clone_url, folder, info.pushed_at, shallow=info.size_kb > SHALLOW_ABOVE_KB)
    try:
        files, commits = stats_from_repo(repo)
    finally:
        repo.close()
    return RepoStats(name=info.name, files=files, commits=commits, language=info.language, stars=info.stars,
                     description=info.description)
