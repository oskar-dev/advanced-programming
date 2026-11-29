import pika

import json

from fastapi import FastAPI, Body
from pathlib import Path
import time

app = FastAPI()


@app.post("/analyze_img/")
def analyze_img(img_url: str = Body(..., media_type="text/plain")):

    connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
    channel = connection.channel()

    channel.queue_declare(queue='images', durable=True, arguments={"x-queue-type": "quorum"})


    request_id = str(time.time_ns())
    payload = {
        "id": request_id,
        "img_url": img_url
    }

    channel.basic_publish(exchange='', routing_key='images', body=json.dumps(payload))

    connection.close()

    return request_id

@app.get("/check")
def check(id: str):
    matches = list(Path("processed").glob(f"{id}-*.jpg"))
    if not matches:
        return None

    people_count = int(matches[0].stem.rsplit("-", 1)[1])
    return {"people_count": people_count}