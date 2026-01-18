from argparse import ArgumentParser
from pathlib import Path

from app.core import BlobObject, Command, register


@register
class HashObjectCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "hash-object"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("-w", "--write", action="store_true")
        parser.add_argument("file", type=Path)

    def execute(self):
        blob = BlobObject.from_file(self._args.file)
        sha = blob.write() if self._args.write else blob.sha
        print(sha, end="")
