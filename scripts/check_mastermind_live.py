import sys

from check_mastermind import main


if __name__ == "__main__":
    raise SystemExit(main(["--live", *sys.argv[1:]]))
