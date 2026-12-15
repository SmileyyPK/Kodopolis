"""python -m repopolis"""
import sys


def main() -> None:
    from .hub import parse
    from .legacy import migrate

    migrate()  # dane i autostart ze starej nazwy (Kodopolis) przechodzą na Repopolis

    hub = parse(sys.argv[1:])  # SmileyyHub: --settings, --language en|pl
    if sys.platform == "darwin":
        from .mac import run
    elif sys.platform == "win32":
        from .win import run
    else:
        sys.exit("Repopolis runs on macOS and Windows.")
    if hub.language:
        save_language(hub.language)
    run(open_settings=hub.settings)


def save_language(code: str) -> None:
    from .core import Settings, data_dir

    path = data_dir() / "settings.json"
    settings = Settings.load(path)
    settings.language = code
    path.parent.mkdir(parents=True, exist_ok=True)
    settings.save(path)


if __name__ == "__main__" or getattr(sys, "frozen", False):
    main()
