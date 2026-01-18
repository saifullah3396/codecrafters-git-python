from pathlib import Path
import zlib
from argparse import ArgumentParser
from .base import Command


class CatFileCommand(Command):
    def add_arguments(self, parser: ArgumentParser):
        parser.add_argument("-p", "--print", action="store_true")
        parser.add_argument("hash")
    
    def execute(self, args):
        if args.print:
            object_path = Path(".git/objects") / args.hash[:2] / args.hash[2:]
            with open(object_path, "rb") as f:
                content = zlib.decompress(f.read())
                _, content = content.split(b'\x00', 1)
                print(content.decode(), end="")
