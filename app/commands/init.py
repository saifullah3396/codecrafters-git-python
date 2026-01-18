import logging
from pathlib import Path

from .base import Command
from .registry import register


@register
class InitCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "init"

    def execute(self):
        Path(".git").mkdir()
        Path(".git/objects").mkdir()
        Path(".git/refs").mkdir()
        Path(".git/HEAD").write_text("ref: refs/heads/main\n")
        logging.info("Initialized git directory")
