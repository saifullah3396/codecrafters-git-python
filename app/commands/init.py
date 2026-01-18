import logging
from pathlib import Path
from argparse import ArgumentParser
from .base import Command


class InitCommand(Command):
    def add_arguments(self, parser: ArgumentParser):
        pass  # No additional arguments needed
    
    def execute(self, args):
        Path(".git").mkdir()
        Path(".git/objects").mkdir()
        Path(".git/refs").mkdir()
        Path(".git/HEAD").write_text("ref: refs/heads/main\n")
        logging.info("Initialized git directory")
