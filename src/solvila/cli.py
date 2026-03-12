"""
Solvila CLI Module

Main entry point for the Solvila CLI tool.
Defines all CLI commands using Click.
"""

import click

from .config import Config, save_config, load_config
from .logger import log
from .publisher import publish_message, publish_to_queue
from .subscriber import subscribe_to_topic
from .queue_receiver import receive_from_queue


@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """Solvila - Solace Messaging Debug Tool

    A lightweight CLI debugging and testing tool for Solace PubSub+ messaging systems.
    """
    if ctx.invoked_subcommand is None:
        # Start interactive shell mode
        interactive_shell()


@cli.command()
def configure():
    """Configure broker credentials.

    Prompts for Solace connection details and saves them to ~/.solvila/config.json
    """
    click.echo("")
    click.echo(click.style("Solvila Configuration", fg="cyan", bold=True))
    click.echo("-" * 30)
    click.echo("")

    config = Config()

    config.host = click.prompt("Broker Host", default="tcp://localhost:55555")
    config.vpn = click.prompt("Message VPN", default="default")
    config.username = click.prompt("Username", default="admin")
    config.password = click.prompt("Password", hide_input=True, default="admin")

    click.echo("")

    if save_config(config):
        log.success("Configuration saved to ~/.solvila/config.json")
    else:
        log.error("Failed to save configuration")


@cli.command()
def test():
    """Test broker connection.

    Loads stored configuration and attempts to connect to the Solace broker.
    """
    log.info("Loading configuration")

    config = load_config()
    if not config:
        return

    log.info(f"Connecting to broker {config.host}")

    try:
        from solace.messaging.messaging_service import MessagingService

        broker_props = {
            "solace.messaging.transport.host": config.host,
            "solace.messaging.service.vpn-name": config.vpn,
            "solace.messaging.authentication.scheme.basic.username": config.username,
            "solace.messaging.authentication.scheme.basic.password": config.password,
        }

        # Check if using TLS (tcps:// or wss://) - disable certificate validation for Solace Cloud
        if config.host.startswith("tcps://") or config.host.startswith("wss://"):
            broker_props["solace.messaging.tls.cert-validated"] = False

        messaging_service = MessagingService.builder().from_properties(broker_props).build()
        messaging_service.connect()

        log.success("Connection established")
        log.plain(f"VPN: {config.vpn}")

        messaging_service.disconnect()

    except Exception as e:
        log.error(f"Unable to connect to broker: {e}")


@cli.command()
@click.argument("topic")
@click.argument("message")
@click.option("--count", "-c", default=1, help="Number of messages to send")
def pub(topic, message, count):
    """Publish message to topic.

    Publishes one or more messages to the specified topic.

    \b
    Examples:
        solvila pub orders/new "Order Created"
        solvila pub test/topic "hello" --count 100
    """
    config = load_config()
    if not config:
        return

    publish_message(config, topic, message, count)


@cli.command(name="pub-queue")
@click.argument("queue_name")
@click.argument("message")
@click.option("--count", "-c", default=1, help="Number of messages to send")
def pub_queue(queue_name, message, count):
    """Publish message directly to queue.

    Publishes one or more messages directly to a queue.

    \b
    Examples:
        solvila pub-queue ordersQueue "Order Created"
        solvila pub-queue testQueue "hello" --count 100
    """
    config = load_config()
    if not config:
        return

    publish_to_queue(config, queue_name, message, count)


@cli.command()
@click.argument("topic")
def sub(topic):
    """Subscribe to topic.

    Subscribes to a topic and displays received messages.
    Supports wildcard subscriptions using * and >.
    Press Ctrl+C to stop listening.

    \b
    Examples:
        solvila sub orders/new
        solvila sub orders/*
        solvila sub orders/>
    """
    config = load_config()
    if not config:
        return

    subscribe_to_topic(config, topic)


@cli.command()
@click.argument("queue_name")
def queue(queue_name):
    """Receive messages from queue.

    Connects to a queue and displays received messages.
    Press Ctrl+C to stop listening.

    \b
    Example:
        solvila queue ordersQueue
    """
    config = load_config()
    if not config:
        return

    receive_from_queue(config, queue_name)


@cli.command(name="help")
@click.pass_context
def show_help(ctx):
    """Show this help menu.

    Displays detailed help information for all commands.
    """
    click.echo("")
    click.echo(click.style("Solvila - Solace Messaging Debug Tool", fg="cyan", bold=True))
    click.echo("")
    click.echo("Commands:")
    click.echo("")
    click.echo(click.style("  configure", fg="green") + "     Configure broker credentials")
    click.echo(click.style("  test", fg="green") + "          Test broker connection")
    click.echo(click.style("  pub", fg="green") + "           Publish message to topic")
    click.echo(click.style("  pub-queue", fg="green") + "     Publish message to queue")
    click.echo(click.style("  sub", fg="green") + "           Subscribe to topic")
    click.echo(click.style("  queue", fg="green") + "         Receive messages from queue")
    click.echo(click.style("  help", fg="green") + "          Show this help menu")
    click.echo("")
    click.echo("For command-specific help, use: solvila <command> --help")
    click.echo("")


def interactive_shell():
    """Start an interactive shell for Solvila commands."""
    import shlex
    import sys

    click.echo("")
    click.echo(click.style("=" * 50, fg="cyan"))
    click.echo(click.style("  Solvila - Solace Messaging Debug Tool", fg="cyan", bold=True))
    click.echo(click.style("=" * 50, fg="cyan"))
    click.echo("")
    click.echo("Interactive Mode - Type commands without 'solvila' prefix")
    click.echo("Type 'help' for commands, 'exit' or 'quit' to close")
    click.echo("")

    while True:
        try:
            # Show prompt
            user_input = click.prompt(
                click.style("solvila", fg="green", bold=True),
                prompt_suffix="> ",
                default="",
                show_default=False
            )

            # Handle empty input
            if not user_input.strip():
                continue

            # Handle exit commands
            if user_input.strip().lower() in ["exit", "quit", "q"]:
                click.echo("")
                log.info("Goodbye!")
                break

            # Parse the command
            try:
                args = shlex.split(user_input)
            except ValueError as e:
                log.error(f"Invalid command: {e}")
                continue

            if not args:
                continue

            # Execute the command
            try:
                cli.main(args=args, standalone_mode=False)
            except click.exceptions.UsageError as e:
                log.error(str(e))
            except SystemExit:
                pass  # Ignore SystemExit from Click
            except Exception as e:
                log.error(f"Command failed: {e}")

            click.echo("")

        except (KeyboardInterrupt, EOFError):
            click.echo("")
            log.info("Goodbye!")
            break


def main():
    """Main entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
