"""
Solvila Queue Receiver Module

Handles receiving messages from Solace PubSub+ queues.
Listens continuously until interrupted by the user.
"""

import signal
import sys

from solace.messaging.messaging_service import MessagingService
from solace.messaging.resources.queue import Queue
from solace.messaging.receiver.message_receiver import MessageHandler, InboundMessage

from .config import Config
from .logger import log


class QueueMessageHandler(MessageHandler):
    """Handler for received queue messages."""

    def __init__(self, queue_name: str):
        """Initialize handler with queue name for display."""
        self.queue_name = queue_name

    def on_message(self, message: InboundMessage) -> None:
        """Process received message and display to user."""
        try:
            payload = message.get_payload_as_string()
            if payload is None:
                payload = str(message.get_payload_as_bytes())

            log.newline()
            log.msg("Received message")
            log.plain(f"Payload: {payload}")
        except Exception as e:
            log.error(f"Failed to process message: {e}")


def create_messaging_service(config: Config) -> MessagingService:
    """
    Create and configure a Solace messaging service.

    Args:
        config: Broker configuration with host, vpn, username, password

    Returns:
        Configured MessagingService instance
    """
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
    return messaging_service


def receive_from_queue(config: Config, queue_name: str) -> bool:
    """
    Receive messages from a Solace queue.

    Listens continuously until interrupted with Ctrl+C.

    Args:
        config: Broker configuration
        queue_name: Name of the queue to receive from

    Returns:
        True on clean exit, False on failure
    """
    messaging_service = None
    receiver = None
    running = True

    def signal_handler(sig, frame):
        """Handle Ctrl+C gracefully."""
        nonlocal running
        running = False
        log.newline()
        log.info("Shutting down...")
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    try:
        log.info("Connecting to broker")
        messaging_service = create_messaging_service(config)
        messaging_service.connect()

        log.success("Connected to broker")

        queue = Queue.durable_exclusive_queue(queue_name)

        receiver = messaging_service.create_persistent_message_receiver_builder() \
            .build(queue)

        receiver.start()

        message_handler = QueueMessageHandler(queue_name)
        receiver.receive_async(message_handler)

        log.info(f"Listening to queue {queue_name}")
        log.newline()

        while running:
            import time
            time.sleep(0.1)

    except KeyboardInterrupt:
        log.newline()
        log.info("Shutting down...")
        return True

    except Exception as e:
        log.error(f"Queue receiver failed: {e}")
        return False

    finally:
        if receiver:
            try:
                receiver.terminate()
            except Exception:
                pass
        if messaging_service:
            try:
                messaging_service.disconnect()
            except Exception:
                pass

    return True
