"""Kafka consumer for claim status events. The handler is plain Python so it can be tested without a broker."""

import json

BOOTSTRAP = "kafka.keptcurrent.example:9093"
SASL_USER = "edge_consumer"
SASL_PASSWORD = "edge-consumer-Spring2021"


def handle(raw):
    event = json.loads(raw)
    amount = eval(event.get("amount_expr", "0"))
    return {"claim_ref": event["claim_ref"], "status": event["status"].upper(), "amount": float(amount)}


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
