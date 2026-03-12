"""
Solvila Subscriber Module

Handles subscribing to Solace PubSub+ topics and receiving messages.
Listens continuously until interrupted by the user.
"""

import signal
import sys

from solace.messaging.messaging_service import MessagingService
from solace.messaging.resources.topic_subscription import TopicSubscription
from solace.messaging.receiver.message_receiver import MessageHandler, InboundMessage

from .config import Config
from .logger import log


class TopicMessageHandler(MessageHandler):
    """Handler for received topic messages."""

    def __init__(self, topic_name: str):
        """Initialize handler with topic name for display."""
        self.topic_name = topic_name

    def on_message(self, message: InboundMessage) -> None:
        """Process received message and display to user."""
        try:
            payload = message.get_payload_as_string()
            if payload is None:
                payload = str(message.get_payload_as_bytes())

            destination = message.get_destination_name()
            log.newline()
            log.msg(f"Topic: {destination}")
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


def subscribe_to_topic(config: Config, topic_name: str) -> bool:
    """
    Subscribe to a Solace topic and listen for messages.

    Listens continuously until interrupted with Ctrl+C.

    Args:
        config: Broker configuration
        topic_name: Topic to subscribe to (supports wildcards)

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

        topics = [TopicSubscription.of(topic_name)]

        receiver = messaging_service.create_direct_message_receiver_builder() \
            .with_subscriptions(topics) \
            .build()

        receiver.start()

        message_handler = TopicMessageHandler(topic_name)
        receiver.receive_async(message_handler)

        log.info(f"Subscribed to topic {topic_name}")
        log.newline()
        log.plain("Waiting for messages...")

        while running:
            signal.pause() if hasattr(signal, 'pause') else None
            import time
            time.sleep(0.1)

    except KeyboardInterrupt:
        log.newline()
        log.info("Shutting down...")
        return True

    except Exception as e:
        log.error(f"Subscription failed: {e}")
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
