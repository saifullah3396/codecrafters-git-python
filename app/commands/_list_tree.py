from argparse import ArgumentParser

from app.core import Command, TreeObject, register


@register
class ListTreeCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "ls-tree"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("--name-only", action="store_true")
        parser.add_argument("tree_sha")

    def execute(self):
        tree = TreeObject.read(self._args.tree_sha)
        tree.list(name_only=self._args.name_only)
