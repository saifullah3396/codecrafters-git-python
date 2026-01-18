import logging
import sys

from app.parser import GitCommandManager


def main():
    logging.info("Logs from your program will appear here!", file=sys.stderr)

    GitCommandManager.parse_and_execute(sys.argv)


if __name__ == "__main__":
    main()
