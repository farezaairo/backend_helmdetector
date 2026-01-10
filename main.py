import json
import time
import base64
from io import BytesIO
from PIL import Image
from fastapi import FastAPI
from paho.mqtt import client as mqtt

app = FastAPI()

HELM_DATA   = {}
HELM_IMAGE  = {}

# ===== MQTT CONFIG (HiveMQ Cloud) =====
MQTT_BROKER = "a6ba19304d3b42309f1342d59d8a5254.s1.eu.hivemq.cloud"
MQTT_PORT   = 8883
MQTT_USER   = "Alpha"
MQTT_PASS   = "Centauri1"

DATA_TOPIC  = "helm/data/#"
IMAGE_TOPIC = "helm/image/#"

# ===== MQTT CALLBACK =====
def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        payload["time"] = time.strftime("%H:%M:%S")

        if msg.topic.startswith("helm/data"):
            HELM_DATA[payload["id"]] = payload

        elif msg.topic.startswith("helm/image"):
            HELM_IMAGE[payload["id"]] = payload["image"]

    except Exception as e:
        print("MQTT ERROR:", e)

# ===== MQTT INIT =====
mqtt_client = mqtt.Client()
mqtt_client.username_pw_set(MQTT_USER, MQTT_PASS)
mqtt_client.tls_set()
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT)
mqtt_client.subscribe(DATA_TOPIC)
mqtt_client.subscribe(IMAGE_TOPIC)
mqtt_client.loop_start()

# ===== API =====
@app.get("/data")
def get_data():
    return HELM_DATA

@app.get("/image/{helm_id}")
def get_image(helm_id: str):
    return {"image": HELM_IMAGE.get(helm_id)}

@app.get("/")
def root():
    return {"status": "MQTT Worker Running"}

