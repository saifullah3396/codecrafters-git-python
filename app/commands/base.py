from abc import ABC, abstractmethod
from argparse import ArgumentParser


class Command(ABC):
    @abstractmethod
    def add_arguments(self, parser: ArgumentParser):
        """Add command-specific arguments to the parser."""
        pass
    
    @abstractmethod
    def execute(self, args):
        """Execute the command with parsed arguments."""
        pass
