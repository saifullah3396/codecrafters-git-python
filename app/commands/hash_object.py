import hashlib
import zlib
from argparse import ArgumentParser
from pathlib import Path

from .base import Command
from .registry import register


@register
class HashObjectCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "hash-object"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("-w", "--write", action="store_true")
        parser.add_argument("file", type=Path)

    def execute(self):
        object_bytes = Path(self.args.file).read_bytes()
        size = len(object_bytes)
        content = b"blob " + str(size).encode() + b"\x00" + object_bytes
        sha_1_hash = hashlib.sha1(content)
        if self.args.write:
            git_object_path = (
                Path(".git/objects")
                / sha_1_hash.hexdigest()[:2]
                / sha_1_hash.hexdigest()[2:]
            )
            git_object_path.parent.mkdir(parents=True, exist_ok=True)
            git_object_path.write_bytes(zlib.compress(content))
        print(sha_1_hash.hexdigest(), end="")
