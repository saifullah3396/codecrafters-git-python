"""Command registry for Git commands."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._command import Command

# Global registry to store all commands
_command_registry: dict[str, type[Command]] = {}


def register(command_class: type[Command]) -> type[Command]:
    """
    Decorator to register a command class.

    Usage:
        @register
        class MyCommand(Command):
            @classmethod
            def command_name(cls) -> str:
                return "my-command"
    """
    _command_registry[command_class.command_name()] = command_class
    return command_class


def get_command(name: str) -> type[Command] | None:
    """Get a command class by name."""
    return _command_registry.get(name)


def get_all_commands() -> dict[str, type[Command]]:
    """Get all registered commands."""
    return _command_registry.copy()
