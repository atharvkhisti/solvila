"""
Solvila Logger Module

Provides formatted CLI logging with colored output tags.
Supports [INFO], [SUCCESS], [ERROR], and [MSG] log levels.
"""

import click


class Logger:
    """Formatted CLI logger with colored output tags."""

    @staticmethod
    def info(message: str) -> None:
        """Print an info message with [INFO] tag."""
        click.echo(click.style("[INFO] ", fg="cyan", bold=True) + message)

    @staticmethod
    def success(message: str) -> None:
        """Print a success message with [SUCCESS] tag."""
        click.echo(click.style("[SUCCESS] ", fg="green", bold=True) + message)

    @staticmethod
    def error(message: str) -> None:
        """Print an error message with [ERROR] tag."""
        click.echo(click.style("[ERROR] ", fg="red", bold=True) + message)

    @staticmethod
    def msg(message: str) -> None:
        """Print a message with [MSG] tag for received messages."""
        click.echo(click.style("[MSG] ", fg="yellow", bold=True) + message)

    @staticmethod
    def plain(message: str) -> None:
        """Print a plain message without tags."""
        click.echo(message)

    @staticmethod
    def newline() -> None:
        """Print an empty line for formatting."""
        click.echo()


# Global logger instance for convenience
log = Logger()
