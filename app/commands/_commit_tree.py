from argparse import ArgumentParser

from app.core import Command, register
from app.core._commit import CommitObject


@register
class CommitTreeCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "commit-tree"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("tree_sha")
        parser.add_argument("-p", "--parent")
        parser.add_argument("-m", "--message", required=True)

    def execute(self):
        commit_sha = CommitObject(
            self._args.tree_sha,
            parent=self._args.parent,
            message=self._args.message,
        ).write()
        print(commit_sha, end="")
