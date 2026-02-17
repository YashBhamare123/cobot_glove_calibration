# Real-time Sensor Data Classification with Online Learning

This repository contains scripts for real-time processing and classification of sensor data using MQTT and an online machine learning model (Hoeffding Tree from the `river` library). The setup is designed to receive analog sensor readings, from an ESP32, process them, and learn/classify patterns on the fly.

## Project Structure

*   `add_mqtt.py`: A simple MQTT subscriber script to connect to the broker, subscribe to the `esp32/analog` topic, and print received messages. Useful for verifying data flow.
*   `calibrate.py`: The main application for online training and evaluation of a Hoeffding Tree classifier. It extracts features (percentiles and mean) from incoming sensor data and allows interactive switching between training and evaluation modes for different classes. The trained model is persisted using `pickle`.
*   `mosquitto.conf`: Configuration file for the Mosquitto MQTT broker, setting up a listener on port 1883, allowing anonymous access, and disabling persistence.

## Features

*   **Real-time Data Ingestion**: Utilizes MQTT for receiving sensor data streams.
*   **Online Machine Learning**: Employs `river.tree.HoeffdingTreeClassifier` for incremental learning, suitable for continuous data streams.
*   **Feature Engineering**: Automatically extracts statistical features (80th percentile, 20th percentile, mean) from sensor windows.
*   **Interactive Training/Evaluation**: `calibrate.py` provides a command-line interface to switch between training different classes and evaluating the model's predictions.
*   **Model Persistence**: The trained Hoeffding Tree model is saved and loaded using `pickle`, allowing for continuous improvement across sessions.

## Setup and Installation

### 1. MQTT Broker

First, ensure you have an MQTT broker running. Mosquitto is recommended.

If you have Docker, you can run Mosquitto with the provided configuration:


Install Mosquitto locally (e.g., `brew install mosquitto` on macOS, `sudo apt-get install mosquitto` on Debian/Ubuntu) and run it with the `mosquitto.conf` file:

```bash
mosquitto -c mosquitto.conf
```

### 2. Python Environment

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Usage

### Sending Data (Example - not provided in repo)

Data is expected to be sent to the `esp32/analog` MQTT topic in JSON format, containing `ridge_samples` and `thumb_samples` (lists of numerical values).

Example JSON payload:
```json
{
  "ridge_samples": [100, 105, 98, 102, 103],
  "thumb_samples": [50, 52, 49, 51, 53]
}
```

### Running `add_mqtt.py`

To simply monitor the MQTT topic and print incoming messages:

```bash
python add_mqtt.py
```

### Running `calibrate.py`

This script is used for training and evaluating the ML model.

```bash
python calibrate.py
```

Once `calibrate.py` is running, you will see a prompt in your terminal:

```
========================================
TREE + PERCENTILE EXTRACTION
0-6: Train Class | 9: Eval Mode
========================================
```

*   **Training Mode**: Enter a number from `0` to `6` (corresponding to `Neutral`, `Forward`, `Backwards`, `Left`, `Right`, `Up`, `Down`) to set the target class for incoming data. The model will then learn from the `ridge_samples` and `thumb_samples` it receives, associating them with the `current_y` label.
*   **Evaluation Mode**: Enter `9` to switch to evaluation mode. The script will then predict the class for incoming data and display the prediction and its confidence.

The model state (`hoeffding_percentile.pkl`) will be saved automatically upon exiting the script (e.g., by pressing `Ctrl+C`).

## Model Classes

The `calibrate.py` script uses the following mapping for classification labels:

*   `0`: Neutral
*   `1`: Forward
*   `2`: Backwards
*   `3`: Left
*   `4`: Right
*   `5`: Up
*   `6`: Down
=
