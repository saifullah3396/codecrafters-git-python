from argparse import ArgumentParser
from .commands import InitCommand, CatFileCommand


class GitArgumentParser:
    def __init__(self):
        self.commands = {
            "init": InitCommand(),
            "cat-file": CatFileCommand(),
        }
    
    def parse_and_execute(self, argv):
        if len(argv) < 2:
            raise RuntimeError("No command specified")
        
        command_name = argv[1]
        
        if command_name not in self.commands:
            raise RuntimeError(f"Unknown command #{command_name}")
        
        command = self.commands[command_name]
        parser = ArgumentParser()
        command.add_arguments(parser)
        
        args = parser.parse_args(argv[2:])
        command.execute(args)
