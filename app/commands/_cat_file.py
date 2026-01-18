from argparse import ArgumentParser

from app.core import BlobObject, Command, register


@register
class CatFileCommand(Command):
    @classmethod
    def command_name(cls) -> str:
        return "cat-file"

    def _add_arguments(self, parser: ArgumentParser):
        parser.add_argument("-p", "--print", action="store_true")
        parser.add_argument("sha")

    def execute(self):
        if self._args.print:
            blob = BlobObject.read(self._args.sha)
            print(blob, end="")
