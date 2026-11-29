import json

import cv2
import numpy as np
import pika

import requests

#Rabbit
connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost'))
channel = connection.channel()

channel.queue_declare(queue='images', durable=True, arguments={"x-queue-type": "quorum"})

#cv
people_detector = cv2.HOGDescriptor()
people_detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

def detect_people(img):
    boxes, _ = people_detector.detectMultiScale(
        img,
        winStride=(8,8),
        padding=(8,8),
        scale=1.05
    )
    return boxes

# todo: handle invali urls
def download_image(url: str):
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return response.content

def on_img_consume(ch, method, properties, body):
    print(f"Received img: {body.decode()}")
    img_req = json.loads(body.decode())

    img_content = download_image(img_req['img_url'])
    img_buffer = np.frombuffer(img_content, dtype=np.uint8)
    img = cv2.imdecode(img_buffer, cv2.IMREAD_COLOR)

    if img is None:
        return

    boxes = detect_people(img)
    people_count = len(boxes)
    print(f"Detected: {people_count} people")

    for (x, y, width, height) in boxes:
        cv2.rectangle(img, (x, y), (x + width, y + height), (0, 255, 0), 2)

    cv2.imwrite(f"processed/{img_req['id']}-{people_count}.jpg", img)


channel.basic_consume(queue='images', on_message_callback=on_img_consume, auto_ack=True)
channel.start_consuming()

connection.close()