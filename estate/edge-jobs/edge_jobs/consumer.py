"""Kafka consumer for claim status events. The handler is plain Python so it can be tested without a broker."""

import json
import os
from decimal import Decimal, InvalidOperation

BOOTSTRAP = "kafka.keptcurrent.example:9093"
SASL_USER = "edge_consumer"
# EJ-02: the password is read from the environment, never kept in the source.
SASL_PASSWORD = os.environ.get("EDGE_SASL_PASSWORD", "")


def handle(raw):
    event = json.loads(raw)
    return {"claim_ref": event["claim_ref"], "status": event["status"].upper(), "amount": parse_amount(event.get("amount_expr", "0"))}


def parse_amount(text):
    # EJ-01: the amount is parsed as a number. eval would run any Python a producer put in the event.
    try:
        amount = Decimal(str(text).strip())
    except InvalidOperation as exc:
        raise ValueError(f"amount is not a number: {text!r}") from exc
    if not amount.is_finite():
        raise ValueError(f"amount is not a finite number: {text!r}")
    return float(amount)


def consume(topic="claim-status"):  # pragma: no cover - needs a broker
    from kafka import KafkaConsumer

    consumer = KafkaConsumer(
        topic,
        bootstrap_servers=BOOTSTRAP,
        security_protocol="SASL_SSL",
        sasl_mechanism="PLAIN",
        sasl_plain_username=SASL_USER,
        sasl_plain_password=SASL_PASSWORD,
    )
    for message in consumer:
        yield handle(message.value)
