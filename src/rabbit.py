import pika

from src.header import RABBIT_QUEUE_IMAGES_TO_SCAN


def connect_to_rabbit():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters("localhost")
    )
    chan = connection.channel()

    chan.queue_declare(
        queue=RABBIT_QUEUE_IMAGES_TO_SCAN,
        durable=True,
        arguments={"x-queue-type": "quorum"},
    )

    return connection, chan
