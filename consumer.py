import json

import cv2
import numpy as np
import pika

import requests

connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
channel = connection.channel()

channel.queue_declare(queue='images', durable=True, arguments={"x-queue-type": "quorum"})

def download_image(url: str):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.content

def on_img_consume(ch, method, properties, body):
    print(f"Received img: {body.decode()}")
    img_req = json.loads(body.decode())

    img_content = download_image(img_req['url'])
    img_buffer = np.frombuffer(img_content, dtype=np.uint8)
    img = cv2.imdecode(img_buffer, cv2.IMREAD_COLOR)

    if img is None:
        return

    cv2.imshow('Image', img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

channel.basic_consume(queue='images', on_message_callback=on_img_consume, auto_ack=True)
channel.start_consuming()

connection.close()