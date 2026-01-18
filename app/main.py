import logging
import sys

from app.commands import *  # noqa: F401,F403
from app.core._command_manager import CommandManager


def main():
    logging.info("Logs from your program will appear here!", file=sys.stderr)

    CommandManager.parse_and_execute(sys.argv)


if __name__ == "__main__":
    main()
