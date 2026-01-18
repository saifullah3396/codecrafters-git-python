import zlib
from argparse import ArgumentParser
from pathlib import Path

from .base import Command
from .registry import register


@register
class CatFileCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "cat-file"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("-p", "--print", action="store_true")
        parser.add_argument("hash")

    def execute(self):
        if self.args.print:
            object_path = Path(".git/objects") / self.args.hash[:2] / self.args.hash[2:]
            with open(object_path, "rb") as f:
                content = zlib.decompress(f.read())
                _, content = content.split(b"\x00", 1)
                print(content.decode(), end="")
