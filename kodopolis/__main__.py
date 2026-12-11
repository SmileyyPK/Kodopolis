"""python -m kodopolis"""
import sys


def main() -> None:
    if sys.platform == "darwin":
        from .mac import run
    elif sys.platform == "win32":
        from .win import run
    else:
        sys.exit("Kodopolis runs on macOS and Windows.")
    run()


if __name__ == "__main__" or getattr(sys, "frozen", False):
    main()
