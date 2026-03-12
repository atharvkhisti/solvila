"""
Solvila Publisher Module

Handles publishing messages to Solace PubSub+ topics and queues.
Supports single message and multi-message (performance testing) modes.
"""

from solace.messaging.messaging_service import MessagingService
from solace.messaging.resources.topic import Topic

from .config import Config
from .logger import log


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


def publish_message(config: Config, topic_name: str, payload: str, count: int = 1) -> bool:
    """
    Publish message(s) to a Solace topic.

    Args:
        config: Broker configuration
        topic_name: Destination topic name
        payload: Message payload string
        count: Number of messages to send (default: 1)

    Returns:
        True on success, False on failure
    """
    messaging_service = None
    publisher = None

    try:
        log.info("Connecting to broker")
        messaging_service = create_messaging_service(config)
        messaging_service.connect()

        publisher = messaging_service.create_direct_message_publisher_builder().build()
        publisher.start()

        topic = Topic.of(topic_name)

        if count == 1:
            log.info("Publishing message")
            log.newline()
            log.plain(f"Topic: {topic_name}")
            log.plain(f"Payload: {payload}")
            log.newline()

            outbound_msg = messaging_service.message_builder().build(payload)
            publisher.publish(destination=topic, message=outbound_msg)

            log.success("Message sent")
        else:
            log.info(f"Sending {count} messages")
            log.newline()

            for i in range(1, count + 1):
                outbound_msg = messaging_service.message_builder().build(payload)
                publisher.publish(destination=topic, message=outbound_msg)
                log.plain(f"Message {i} sent")

            log.newline()
            log.success("All messages sent")

        return True

    except Exception as e:
        log.error(f"Failed to publish message: {e}")
        return False

    finally:
        if publisher:
            try:
                publisher.terminate()
            except Exception:
                pass
        if messaging_service:
            try:
                messaging_service.disconnect()
            except Exception:
                pass


def publish_to_queue(config: Config, queue_name: str, payload: str, count: int = 1) -> bool:
    """
    Publish message(s) directly to a Solace queue.

    Uses the special #P2P/QUE/ topic prefix to route messages directly to a queue.

    Args:
        config: Broker configuration
        queue_name: Destination queue name
        payload: Message payload string
        count: Number of messages to send (default: 1)

    Returns:
        True on success, False on failure
    """
    messaging_service = None
    publisher = None

    try:
        log.info("Connecting to broker")
        messaging_service = create_messaging_service(config)
        messaging_service.connect()

        publisher = messaging_service.create_direct_message_publisher_builder().build()
        publisher.start()

        # Use special topic format to publish directly to queue
        queue_topic = Topic.of(f"#P2P/QUE/{queue_name}")

        if count == 1:
            log.info("Publishing message to queue")
            log.newline()
            log.plain(f"Queue: {queue_name}")
            log.plain(f"Payload: {payload}")
            log.newline()

            outbound_msg = messaging_service.message_builder().build(payload)
            publisher.publish(destination=queue_topic, message=outbound_msg)

            log.success("Message sent to queue")
        else:
            log.info(f"Sending {count} messages to queue")
            log.newline()

            for i in range(1, count + 1):
                outbound_msg = messaging_service.message_builder().build(payload)
                publisher.publish(destination=queue_topic, message=outbound_msg)
                log.plain(f"Message {i} sent")

            log.newline()
            log.success("All messages sent to queue")

        return True

    except Exception as e:
        log.error(f"Failed to publish to queue: {e}")
        return False

    finally:
        if publisher:
            try:
                publisher.terminate()
            except Exception:
                pass
        if messaging_service:
            try:
                messaging_service.disconnect()
            except Exception:
                pass
