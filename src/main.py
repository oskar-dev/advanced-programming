import json

from fastapi import FastAPI, status

from src.header import (
    DetectionRequest,
    RABBIT_QUEUE_IMAGES_TO_SCAN,
    Status,
    Type,
)
from src.rabbit import connect_to_rabbit


class DectectEnqueuedDTO:
    id: str
    status: str


app = FastAPI()


@app.get("/api/v1/detect/disk", status_code=status.HTTP_202_ACCEPTED)
def getDetect(path: str):
    request = DetectionRequest(Type.FILE, path)

    conn, chan = connect_to_rabbit()

    chan.basic_publish(
        exchange="",
        routing_key=RABBIT_QUEUE_IMAGES_TO_SCAN,
        body=json.dumps(request.to_dict()).encode("utf-8"),
    )

    conn.close()

    response = DectectEnqueuedDTO()
    response.id = request.id.__str__()
    response.status = request.status.value

    return response


@app.get("/api/v1/detect/url", status_code=status.HTTP_202_ACCEPTED)
def getDetectUrl(url: str):
    request = DetectionRequest(Type.URL, url)

    conn, chan = connect_to_rabbit()

    chan.basic_publish(
        exchange="",
        routing_key=RABBIT_QUEUE_IMAGES_TO_SCAN,
        body=json.dumps(request.to_dict()).encode("utf-8"),
    )

    conn.close()

    response = DectectEnqueuedDTO()
    response.id = request.id.__str__()
    response.status = request.status.value

    return response


@app.post("/api/v1/upload")
def postImage():
    pass
