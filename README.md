<p align="center">
  <img src="docs/icon.svg" width="128" height="128" alt="Repopolis icon">
</p>

<h1 align="center">Repopolis</h1>

<p align="center">
  <b>Your GitHub code as a 3D city – an animated wallpaper for macOS and Windows.</b><br>
  Every repository is a district, every file is a building. Height is the number of lines, and colour shows how often the file has changed.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/Repopolis/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/Repopolis?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-menu%20bar-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Three.js-r160-000000?logo=threedotjs&logoColor=white" alt="Three.js">
  <img src="https://img.shields.io/badge/git-dulwich-F05032?logo=git&logoColor=white" alt="dulwich">
  <img src="https://img.shields.io/badge/language-English%20%7C%20Polski-444" alt="English and Polish">
  <a href="https://github.com/SmileyyPK/Repopolis/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/Repopolis/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · all my apps in one place
</p>

<p align="center">
  <img src="docs/screenshot.jpg" alt="Repopolis wallpaper: a night city built from @SmileyyPK's repositories, named districts and buildings with lit windows">
</p>

---

## At a glance

| Step | What happens |
|:---:|---|
| **1** | You launch Repopolis. An icon with buildings appears in the menu bar (Mac) or in the tray (Windows). |
| **2** | You enter a GitHub login, e.g. `torvalds`. The app fetches their public repositories and counts the code. |
| **3** | A city grows on your desktop, under the icons. The camera slowly circles, and the most frequently changed files glow red. |

All settings live in the menu. There is no app window.

## Contents

- [Features](#-features)
- [Download](#-download)
- [Menu](#-menu)
- [How it counts](#-how-it-counts)
- [How the wallpaper works](#️-how-the-wallpaper-works)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Renamed from Kodopolis](#renamed-from-kodopolis)
- [Uninstall](#uninstall)
- [Privacy](#privacy)
- [License](#license)

## ✨ Features

| | Feature | Description |
|---|---|---|
| 🏙️ | **A city of code** | Enter a GitHub login and Repopolis goes through all of its public repositories and builds a city from them. |
| 📏 | **Height = lines** | The more lines a file has, the taller the building. Heights are relative to the largest file, so every city has a nice skyline. |
| 🔥 | **Colour = changes** | Rarely changed files are grey, frequently changed ones get redder and redder. Lights pulse above the hottest files. |
| 🖼️ | **Animated wallpaper** | The city lives on your desktop, under the icons: the camera slowly circles, windows glow, and after a refresh the buildings rise one by one. |
| 🍎 | **Menu bar menu** | On the Mac you set everything from the icon in the top-right corner, without any window. On Windows from the tray icon next to the clock. |
| 🎨 | **Three styles** | Night (black and red, like the website), Neon and Mono. |
| 🖥️ | **Multiple displays** | Choose where the wallpaper goes: the main display, one specific display or all of them (on the Mac also on every desktop). |
| 🌐 | **English or Polish** | English by default; switch to Polish under **Language** in the menu. The menu and the wallpaper texts change right away. |
| 🚀 | **Open at login** | One switch in the menu. |
| 🔔 | **Update notification** | On start and once a day it checks GitHub for a new version. If there is one, it tells you and **Update to … now** appears in the menu: Repopolis downloads it, checks it, replaces itself and opens again. |
| 🔋 | **Power-friendly** | 30 frames per second by default, a hidden wallpaper draws nothing, and repositories are only downloaded again after they change. |

## 📥 Download

Ready-made builds are in [Releases](https://github.com/SmileyyPK/Repopolis/releases/latest) and on
[smileyypk.github.io](https://smileyypk.github.io):

| System | File |
|---|---|
| macOS (Apple Silicon: M1 and newer) | [Repopolis-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/Repopolis/releases/latest/download/Repopolis-macOS-AppleSilicon.zip) |
| macOS (Intel) | [Repopolis-macOS-Intel.zip](https://github.com/SmileyyPK/Repopolis/releases/latest/download/Repopolis-macOS-Intel.zip) |
| Windows 10 and 11 | [Repopolis-Windows.exe](https://github.com/SmileyyPK/Repopolis/releases/latest/download/Repopolis-Windows.exe) |

**macOS:** unzip, drag `Repopolis.app` to **Applications** and launch it. The app isn't signed with a paid
Apple certificate, so the first time choose **System Settings → Privacy & Security → Open Anyway**. An icon
with buildings appears in the menu bar, together with a dialog asking for a GitHub user.

**Windows:** download and run `Repopolis-Windows.exe` (a single file, no installer). If you see
**“Windows protected your PC”**, click **More info → Run anyway**. The wallpaper uses WebView2, which is
built into Windows 10 and 11.

## 🧭 Menu

| Item | What it does |
|---|---|
| **GitHub user…** | The login whose repositories make up the city (e.g. `torvalds`). |
| **Refresh data** | Fetches changes and rebuilds the city. Progress is shown in the menu. |
| **Style** | Night · Neon · Mono. |
| **Camera** | Stopped · Slow · Normal · Fast. |
| **Building height** | Low · Normal · High. |
| **Number of repositories** | 10 · 25 · 50 · All (most recently changed first). |
| **Smoothness** | 30 fps (power saving) or 60 fps (smooth). |
| **District names** | Labels with the repository name and its number of files and lines. |
| **Include forks** | Whether to include forked repositories. |
| **Show wallpaper** | Hides and shows the wallpaper without quitting the app. |
| **Wallpaper display** | Only shown with several displays: main, a chosen one or all. If a display is disconnected, the wallpaper goes back to the main one. |
| **Preview in a window** | The same city in a regular window. |
| **GitHub token…** | Optional, for a higher request limit (see below). |
| **Open at login** (Windows: **Start with Windows**) | Starts together with the system. |
| **Language** | English (default) or Polski. Saved with the other settings and applied immediately. |
| **Check for updates…** | Asks GitHub for a new version. If there is one, the item turns into **Update to … now**. |

On Windows, double-clicking the tray icon opens the user dialog.

**Started from [SmileyyHub](https://github.com/SmileyyPK/SmileyyHub).** The hub passes `--language en|pl`
(saved like **Language** in the menu) and, for **Open full settings**, `--settings`: the settings live in this
menu, so Repopolis opens it by itself right after starting (or asks for the GitHub user when none is set yet).

## 🔎 How it counts

1. **The repository list** comes from the GitHub API: the user's public repositories, without empty ones and
   (by default) without forks, most recently changed first.
2. **Every repository is cloned** into a cache (`~/Library/Caches/Repopolis` on the Mac,
   `%LOCALAPPDATA%\Repopolis` on Windows) with [dulwich](https://www.dulwich.io/), a git written in Python.
   You don't need git installed. On the next refresh, unchanged repositories are not downloaded again.
3. **Lines** are the number of lines of each file in the latest state of the default branch. Binary files,
   files over 2 MB, dependencies (`node_modules`, `vendor`, `venv`…), build output (`dist`, `build`…)
   and generated files (`*.min.js`, `package-lock.json`, `*.lock`…) are skipped.
4. **Changes** are the number of commits (out of the last 3000) that touched the file. A building's “heat” is
   `log(1 + changes) / log(1 + most changes in the city)`, so differences are visible even with a few commits.
5. **Layout:** within a district, buildings stand in a square grid grouped by folder, and districts are laid
   out in rows from the largest. Each district has at most 400 buildings (the largest files).

**GitHub limit.** Without a token the API allows 60 requests per hour. Repopolis uses one request per
100 repositories (cloning does the rest), so this is usually enough. If you switch users often, add a
**token** in the menu (a “fine-grained” token with no permissions, for public data only, is enough).
The token stays on your computer and never reaches the city page.

## 🖼️ How the wallpaper works

| | macOS | Windows |
|---|---|---|
| Wallpaper window | `NSWindow` at desktop level (under Finder's icons), on the chosen displays and every desktop | a WebView2 window pinned under the desktop icons (the `WorkerW` layer, also on Windows 11 24H2) covering the chosen displays; every 3 s it checks that it is still in place (Explorer restart, display changes) |
| Page engine | WKWebView (Safari) | WebView2 (Edge) via [pywebview](https://pywebview.flowrl.com/) |
| Menu | `NSStatusItem` in the menu bar | tray icon ([pystray](https://github.com/moses-palmer/pystray)) |
| Open at login | agent in `~/Library/LaunchAgents` | `Run` key in the user's registry |
| Settings | `~/Library/Application Support/Repopolis` | `%APPDATA%\Repopolis` |

The city is drawn by [Three.js](https://threejs.org/) (bundled with the app, works offline). All buildings
are a single instanced mesh (`InstancedMesh`), so even several thousand files render quickly. Building
windows are a glowing texture (`emissiveMap`) repeated according to the building's height.

The Python app runs a small server on `127.0.0.1` (random port, local only). Once a second the page asks for
the state and fetches the new city or settings (including the language) when something changes.

## Build from source

**Requirements:** Python 3.12.

```bash
git clone https://github.com/SmileyyPK/Repopolis.git
cd Repopolis
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m repopolis                # run
python -m pytest                   # tests
pip install pyinstaller
python packaging/build.py          # dist/upload/Repopolis-…
```

The tests cover: fetching the repository list (paging, forks, empty repositories, readable 404, rate-limit
and token errors), counting lines and changes on a real repository created in the test, skipping
dependencies and binary files, the city layout (districts don't overlap, the city is centred), refreshing
in the background (also when one repository fails to download), the local server (no access to files
outside the page, settings saved only with the key), open at login on the Mac, and translations (English
by default, Polish on request, the language is saved, both languages have every text with the same
placeholders). CI runs them on Linux, macOS and Windows, and every build ends with a test of the packaged app.

### Releasing a new version

```bash
git tag v1.0.1
git push --tags
```

The [`release.yml`](.github/workflows/release.yml) workflow builds the macOS (Apple Silicon and Intel)
and Windows versions and publishes them in Releases.

## Architecture

```
repopolis/
├── github.py          // public repository list from the GitHub API, readable errors
├── analyze.py         // clone (dulwich), lines of each file, changes in history, what to skip
├── layout.py          // districts and buildings: grid, shelves, city centre, “heat”
├── core.py            // settings, background refresh, local server for the wallpaper
├── i18n.py            // UI texts in English (default) and Polish
├── mac.py             // macOS: wallpaper (NSWindow + WKWebView) and the menu bar menu
├── win.py             // Windows: wallpaper (WebView2 under the desktop icons) and the tray menu
├── icons.py           // app icon drawn with Pillow
├── updates.py         // update check (GitHub Releases)
├── selfupdate.py      // one-click update: verified download, swap after quitting, restart
└── web/
    ├── index.html     // wallpaper: labels, legend
    ├── city.js        // the city in Three.js: buildings, districts, camera, animations, styles, texts
    ├── prompt.html    // dialog with a text field (Windows)
    └── vendor/        // Three.js r160, Space Grotesk and JetBrains Mono fonts
```

## Renamed from Kodopolis

Version 1.6.0 renamed the app from Kodopolis to Repopolis. On first start it moves the settings, the saved city
and the repository cache to the new `Repopolis` folders and swaps the old open-at-login entry for the new one
(`legacy.py`). After an in-app update the file may still be called `Kodopolis.app` / `Kodopolis-Windows.exe`;
you can rename it. Releases after 1.6.0 no longer include a copy under the old file name, so Kodopolis itself won't find new versions: download Repopolis once from Releases.

## Uninstall

**macOS:** in the menu turn off **Open at login**, choose **Quit**, then delete `Repopolis.app` and the
folders `~/Library/Application Support/Repopolis` and `~/Library/Caches/Repopolis`.

**Windows:** in the menu turn off **Start with Windows**, choose **Quit**, then delete `Repopolis-Windows.exe`
and the folders `%APPDATA%\Repopolis` and `%LOCALAPPDATA%\Repopolis`.

## Privacy

- Repopolis only reads **public** data from GitHub: the repository list and their code.
- Everything is computed on your computer. Nothing is sent anywhere except requests to GitHub
  (including one for the latest Repopolis version, without any of your data). You can turn off the automatic
  update check with the environment variable `SMILEYY_NO_UPDATE_CHECK=1`.
- The wallpaper server listens only on `127.0.0.1`. Only the app's own dialog can change settings through it
  (a random key for every launch).

## License

[MIT](LICENSE): you may use, change and distribute this code as long as you keep the author notice.

[Three.js](https://github.com/mrdoob/three.js) is MIT-licensed, and the
[Space Grotesk](https://github.com/floriankarsten/space-grotesk) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)
fonts are under the SIL Open Font License (license files in `repopolis/web/vendor`).

---

<p align="center">Made by <a href="https://smileyypk.github.io">Smileyy</a> · more apps at <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
