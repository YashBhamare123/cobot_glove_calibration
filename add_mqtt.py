import json
import time
import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 1883
SUB_TOPIC = "esp32/analog"

# Called when connected
def on_connect(client, userdata, flags, rc, properties=None):
    print("Connected:", rc)
    client.subscribe(SUB_TOPIC)

# Listener callback
def on_message(client, userdata, msg):
    data = msg.payload.decode("utf-8")
    print(data)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, keepalive=60)

# Blocking listener loop
client.loop_forever()