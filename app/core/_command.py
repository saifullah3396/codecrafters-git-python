from __future__ import annotations

from abc import ABC, abstractmethod
from argparse import ArgumentParser, Namespace


class CommandDoesNotExist(Exception):
    pass


class Command(ABC):
    """Base class for all Git commands."""

    def __init__(self, args: list[str]):
        self._args = self._parse_args(args)

    def _parse_args(self, args: list[str]) -> Namespace:
        """Parse command-line arguments."""
        parser = ArgumentParser(prog=self.command_name())
        self._add_arguments(parser)
        return parser.parse_args(args)

    def _add_arguments(self, parser: ArgumentParser):
        """Add command-specific arguments to the parser."""
        pass

    @classmethod
    @abstractmethod
    def command_name(cls) -> str:
        """Return the command name as it appears in CLI."""
        pass

    @abstractmethod
    def execute(self):
        """Execute the command with parsed arguments."""
        pass
