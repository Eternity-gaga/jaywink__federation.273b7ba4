import importlib
import logging

from federation.exceptions import NoSuitableProtocolFoundError

logger = logging.getLogger("federation")

PROTOCOLS = (
    "diaspora",
)


def handle_receive(payload, user=None, sender_key_fetcher=None, skip_author_verification=False):
    logger.debug("handle_receive: processing payload: %s", payload)
    found_protocol = None
    for protocol_name in PROTOCOLS:
        protocol = importlib.import_module("federation.protocols.%s.protocol" % protocol_name)
        if protocol.identify_payload(payload):
            found_protocol = protocol

    if found_protocol:
        protocol = found_protocol.Protocol()
        logger.debug("handle_receive: using protocol %s", found_protocol.PROTOCOL_NAME)
        sender, message = protocol.receive(
            payload, skip_author_verification=skip_author_verification, user=user, sender_key_fetcher=sender_key_fetcher)
        logger.debug("handle_receive: sender %s, message %s", sender, message)
    else:
        raise NoSuitableProtocolFoundError()

    mappers = importlib.import_module("federation.entities.%s.mappers" % found_protocol.PROTOCOL_NAME)
    entities = mappers.message_to_objects(message, sender_key_fetcher)
    logger.debug("handle_receive: entities %s", entities)

    return found_protocol.PROTOCOL_NAME, sender, entities
