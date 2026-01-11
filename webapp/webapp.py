#!/usr/bin/env python3
import os
import json
from datetime import datetime
from flask import Flask, render_template
import paho.mqtt.client as mqtt

# Use os to set up base, state and templates folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(BASE_DIR, "state")
# This ensures that 'state' folder exists
os.makedirs(STATE_DIR, exist_ok=True)
STATE_PATH = os.path.join(STATE_DIR, "rpi-ws-mqtt.json")
LOGS_PATH = os.path.join(STATE_DIR, "rpi-ws-mqtt-logs.json")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

app = Flask(__name__, template_folder=TEMPLATES_DIR)

# MQTT CONFIG
MQTT_USER_ID = os.getenv("MQTT_USER_ID")
if not MQTT_USER_ID:
    raise RuntimeError("MQTT_USER_ID is not set in the environment.")
MQTT_BROKER = os.getenv("MQTT_BROKER")
if not MQTT_BROKER:
    raise RuntimeError("MQTT_BROKER is not set in the environment.")
MQTT_PORT = 1883
MQTT_TOPIC = f"/{MQTT_USER_ID}/rpi-ws/sensing"


# Creating the Entry which will be used for the JSON File, importing data from MQTT
def create_entry(data):
    data["timestamp"] = datetime.now().isoformat(timespec="seconds")
    entry = {
        "timestamp": data.get("timestamp"),
        "device": data.get("device", "unknown"),
        "indoor_temp": data.get("indoor_temp"),
        "indoor_pressure": data.get("indoor_pressure"),
        "indoor_humidity": data.get("indoor_humidity"),
        "outdoor_temp": data.get("outdoor_temp"),
        "outdoor_pressure": data.get("outdoor_pressure"),
        "outdoor_humidity": data.get("outdoor_humidity"),
        "outdoor_desc": data.get("outdoor_desc"),
        "forecast_3h_temp": data.get("forecast_3h_weather_temp"),
        "forecast_3h_pressure": data.get("forecast_3h_weather_pressure"),
        "forecast_3h_humidity": data.get("forecast_3h_weather_humidity"),
        "forecast_3h_desc": data.get("forecast_3h_weather_desc"),
        "forecast_6h_temp": data.get("forecast_6h_weather_temp"),
        "forecast_6h_pressure": data.get("forecast_6h_weather_pressure"),
        "forecast_6h_humidity": data.get("forecast_6h_weather_humidity"),
        "forecast_6h_desc": data.get("forecast_6h_weather_desc"),
    }
    return entry


# Defining how to save the data from the entries created when capturing the MQTT messages.
def save_data(entry):
    data = json.dumps(entry)
    try:
        with open(STATE_PATH, "w") as f:
            f.write(data)
        print("Saved data:", entry)
    except Exception as e:
        print("Failed to save data:", e)


# Saving entries to the logs file
def save_logs(entry):
    logs = json.dumps(entry)
    try:
        with open(LOGS_PATH, "a") as f:
            f.write(logs + "\n")
        print("Saved logs:", entry)
    except Exception as e:
        print("Failed to save logs:", e)


# Loading the latest data from the JSON file
def load_state():
    # Try to open the log file in read mode
    try:
        # Open the file and return its content
        with open(STATE_PATH, "r") as f:
            return json.load(f)
    # If the file does not exist, return None
    except FileNotFoundError:
        return None
    # Catch any other exception and print an error message, then return None
    except Exception as e:
        print("Error loading state:", e)
        return None


# Loading the Logs from the logs JSON file
def load_logs():
    # Try to open the log file in read mode
    try:
        # Open the file and read all lines into a list
        with open(LOGS_PATH, "r") as f:
            lines = f.readlines()
    # If the file does not exist, return None
    except FileNotFoundError:
        return None
    # Catch any other exception and print an error message, then return None
    except Exception as e:
        print("Error opening logs:", e)
        return None
    # Defining a new list of "rows"
    rows = []
    # Looping through each line in the lines of the JSON file
    for line in lines:
        # Removing whitespaces from the lines
        line = line.strip()
        # Turning the JSON string into Python objects and appending each line as rows
        rows.append(json.loads(line))

    # Returning the list of the JSON objects
    return rows


# Defining Flask route for index
@app.route("/")
def index():
    # Load the current state
    state = load_state()
    # Render template
    return render_template(
        "index.html", broker=MQTT_BROKER, topic=MQTT_TOPIC, state=state
    )


# Defining Flask route for history
@app.route("/history")
def history():
    # Load all logs
    recent = load_logs()
    # Reverse so newest entries appear first
    recent = list(reversed(recent))
    # Render template
    return render_template("history.html", rows=recent)


# MQTT callbacks
def on_connect(client, userdata, flags, rc):
    print("MQTT connected with result code", rc)
    if rc == 0:
        client.subscribe(MQTT_TOPIC)
        print("Subscribed to: MQTT_TOPIC")
    else:
        print("MQTT connection failed")


def on_message(client, userdata, msg):
    print("MQTT message on", msg.topic)
    payload_str = msg.payload.decode("utf-8")
    data = json.loads(payload_str)

    entry = create_entry(data)

    # Save the latest data
    save_data(entry)
    save_logs(entry)


# Set up MQTT client
mqtt_client = mqtt.Client()
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()  # run MQTT network loop in background thread

# Entrypoint
if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
