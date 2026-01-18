from ._command import CommandDoesNotExist
from ._registry import get_command


class CommandManager:
    @staticmethod
    def parse_and_execute(argv):
        if len(argv) < 2:
            raise RuntimeError("No command specified")
        command_name = argv[1]
        command_args = argv[2:]

        command_class = get_command(command_name)
        if command_class is None:
            raise CommandDoesNotExist(f"Command '{command_name}' does not exist.")

        command = command_class(args=command_args)
        command.execute()
