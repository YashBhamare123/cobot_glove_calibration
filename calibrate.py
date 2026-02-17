import json
import time
import threading
import pickle
import os
import numpy as np
import paho.mqtt.client as mqtt
from river import tree, preprocessing, compose

MODEL_FILE = "hoeffding_percentile.pkl"
current_y = 0  
eval_mode = False
running = True

LABEL_MAP = {
    0: "Neutral", 1: "Forward", 2: "Backwards", 
    3: "Left", 4: "Right", 5: "Up", 6: "Down"
}

if os.path.exists(MODEL_FILE):
    with open(MODEL_FILE, "rb") as f:
        model = pickle.load(f)
    print("--- Loaded existing Percentile Hoeffding Tree ---")
else:
    model = compose.Pipeline(
        preprocessing.StandardScaler(),
        tree.HoeffdingTreeClassifier(grace_period=5)
    )
    print("--- Initialized new Hoeffding Tree (6-Feature Input) ---")

def extract_features(samples, prefix):
    """Computes 80th, 20th percentiles and mean for the signal window."""
    if not samples: return {}
    return {
        f"{prefix}_p80":  np.percentile(samples, 80),
        f"{prefix}_p20":  np.percentile(samples, 20),
        f"{prefix}_mean": np.mean(samples)
    }

def on_message(client, userdata, msg):
    global eval_mode
    try:
        data = json.loads(msg.payload.decode("utf-8"))
        r_list = data.get('ridge_samples', [])[:10]
        t_list = data.get('thumb_samples', [])[:10]

        if len(r_list) < 2 or len(t_list) < 2: return

        x = {}
        x.update(extract_features(r_list, "r"))
        x.update(extract_features(t_list, "t"))

        probs = model.predict_proba_one(x)

        if eval_mode:
            prediction = model.predict_one(x)
            name = LABEL_MAP.get(prediction, "Wait...")
            conf = probs.get(prediction, 0) if prediction is not None else 0
            print(f"[EVAL] Pred: {name:10} | Conf: {conf:.2%}")
        else:
            model.learn_one(x, current_y)
            
            top_preds = sorted(probs.items(), key=lambda i: i[1], reverse=True)[:2]
            prob_str = " | ".join([f"{LABEL_MAP.get(k)}: {v:.1%}" for k, v in top_preds])
            
            target = LABEL_MAP.get(current_y)
            print(f"[TRAIN] Target: {target:10} | Top: {prob_str}")

    except Exception as e:
        print(f"Error: {e}")

def input_listener():
    global current_y, eval_mode
    print("\n" + "="*40)
    print("TREE + PERCENTILE EXTRACTION")
    print("0-6: Train Class | 9: Eval Mode")
    print("="*40 + "\n")
    while running:
        try:
            line = input().strip()
            if line == "9":
                eval_mode = True
                print(">> EVAL MODE ACTIVE")
            elif line.isdigit():
                val = int(line)
                if val in LABEL_MAP:
                    eval_mode = False
                    current_y = val
                    print(f">> TRAINING: {LABEL_MAP[val]}")
        except: pass

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = lambda c, u, f, rc, p=None: c.subscribe("esp32/analog")
client.on_message = on_message

try:
    client.connect("localhost", 1883)
    client.loop_start()
    threading.Thread(target=input_listener, daemon=True).start()
    while True: time.sleep(1)
except KeyboardInterrupt:
    print("\nSaving...")
finally:
    running = False
    client.loop_stop()
    with open(MODEL_FILE, "wb") as f:
        pickle.dump(model, f)
    print("--- Exit ---")