from argparse import ArgumentParser
from pathlib import Path

from app.core import Command, register
from app.core._tree import TreeObject


@register
class WriteTreeCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "write-tree"

    def _add_arguments(self, parser: ArgumentParser):
        pass

    def execute(self):
        working_dir = Path(".").resolve()
        sha = TreeObject.from_dir(working_dir).write()
        print(sha, end="")
