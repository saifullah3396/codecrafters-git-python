import zlib
from argparse import ArgumentParser
from pathlib import Path

from .base import Command
from .registry import register


@register
class ListTreeCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "ls-tree"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("--name-only", action="store_true")
        parser.add_argument("tree_sha")

    def execute(self):
        tree_object_path = (
            Path(".git/objects") / self.args.tree_sha[:2] / self.args.tree_sha[2:]
        )
        with open(tree_object_path, "rb") as f:
            content = zlib.decompress(f.read())
            header, tree_structure = content.split(b"\x00", 1)
            pos = 0
            while pos < len(tree_structure):
                # Find the space separating mode and name
                space_index = tree_structure.find(b" ", pos)
                mode = tree_structure[pos:space_index]
                # Find the null byte separating name and sha
                null_index = tree_structure.find(b"\x00", space_index)
                name = tree_structure[space_index + 1 : null_index]
                sha = tree_structure[null_index + 1 : null_index + 21]
                pos = null_index + 21
                if self.args.name_only:
                    print(name.decode())
                else:
                    print(f"{mode.decode()} {name.decode()} {sha.hex()}")
