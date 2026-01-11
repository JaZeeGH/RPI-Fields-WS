#!/usr/bin/env python3
import os, time, json
from datetime import datetime
import paho.mqtt.client as mqtt
from sense_hat import SenseHat
from controller.weather_handler import (
    get_current_weather,
    current_out_weather,
    get_forecast_3h,
    forecast_3h_weather,
    get_forecast_6h,
    forecast_6h_weather,
)
import threading


# Creating the MQTT_Handler class to be able to run the main program and the button events at the same time.
class MQTT_Handler:
    def __init__(self, TELEMETRY_PERIOD_S=10):
        # Setting MQTT_USER_ID as environment variable
        self.MQTT_USER_ID = os.getenv("MQTT_USER_ID")
        if not self.MQTT_USER_ID:
            raise RuntimeError("MQTT_USER_ID is not set in the environment.")

        # Setting MQTT_BROKER as environment variable
        self.MQTT_BROKER = os.getenv("MQTT_BROKER")
        if not self.MQTT_BROKER:
            raise RuntimeError("MQTT_BROKER is not set in the environment.")

        # Setting default MQTT port
        self.MQTT_PORT = 1883
        # Setting publishing period
        self.TELEMETRY_PERIOD_S = TELEMETRY_PERIOD_S
        # Setting MQTT Topic with environment variable
        self.MQTT_TOPIC = f"/{self.MQTT_USER_ID}/rpi-ws/sensing"
        # Setting MQTT Topic status  with environment variable
        self.STATUS_TOPIC = f"/{self.MQTT_USER_ID}/status"
        # Configuring MQTT client
        self.client = mqtt.Client(client_id=f"{self.MQTT_USER_ID}-edge")

        # Setting up Sense Hat and defining the calibration for tweaking the indoor temp data
        self.sense = SenseHat()
        self.sense.clear()
        self.temp_calibration = 0.6

    # Reading the indoor data from Sense Hat
    def _read_indoor(self):
        return {
            "indoor_temp": round(
                self.sense.get_temperature() * self.temp_calibration, 2
            ),
            "indoor_pressure": round(self.sense.get_pressure(), 2),
            "indoor_humidity": round(self.sense.get_humidity(), 2),
        }

    # Improrting current outdoor data from OpenWeather API
    def _read_outdoor(
        self,
        current_out_temp,
        current_out_pressure,
        current_out_humidity,
        current_out_desc,
    ):
        return {
            "outdoor_temp": current_out_temp,
            "outdoor_pressure": current_out_pressure,
            "outdoor_humidity": current_out_humidity,
            "outdoor_desc": current_out_desc,
        }

    # Improrting 3 hours forecast data from OpenWeather API
    def _read_forecast_3h(
        self,
        forecast_3h_weather_temp,
        forecast_3h_weather_pressure,
        forecast_3h_weather_humidity,
        forecast_3h_weather_desc,
    ):
        return {
            "forecast_3h_weather_temp": forecast_3h_weather_temp,
            "forecast_3h_weather_pressure": forecast_3h_weather_pressure,
            "forecast_3h_weather_humidity": forecast_3h_weather_humidity,
            "forecast_3h_weather_desc": forecast_3h_weather_desc,
        }

    # Improrting 6 hours forecast data from OpenWeather API
    def _read_forecast_6h(
        self,
        forecast_6h_weather_temp,
        forecast_6h_weather_pressure,
        forecast_6h_weather_humidity,
        forecast_6h_weather_desc,
    ):
        return {
            "forecast_6h_weather_temp": forecast_6h_weather_temp,
            "forecast_6h_weather_pressure": forecast_6h_weather_pressure,
            "forecast_6h_weather_humidity": forecast_6h_weather_humidity,
            "forecast_6h_weather_desc": forecast_6h_weather_desc,
        }

    # Setting Last Will & Testament and starting MQTT client loop for the thread
    def start(self):
        self.client.will_set(self.STATUS_TOPIC, payload="offline", qos=1, retain=True)
        self.client.connect(self.MQTT_BROKER, self.MQTT_PORT)
        self.client.loop_start()
        threading.Thread(target=self._publish, daemon=True).start()

    # Stopping the MQTT client loop and disconnecting from MQTT
    def stop(self):
        self.client.publish(self.MQTT_TOPIC, "offline", qos=1, retain=True)
        self.client.disconnect()
        self.client.loop_stop()
        self.running = False

    # Main Publishing function
    def _publish(self):
        next_pub = time.monotonic()
        while True:
            now = time.monotonic()
            if now >= next_pub:
                # Indoor readings
                indoor = self._read_indoor()

                # Current outdoor weather
                current_weather_data = get_current_weather()
                (
                    current_out_temp,
                    current_out_pressure,
                    current_out_humidity,
                    current_out_desc,
                ) = current_out_weather(current_weather_data)

                outdoor = self._read_outdoor(
                    current_out_temp,
                    current_out_pressure,
                    current_out_humidity,
                    current_out_desc,
                )

                # 3 hours forecast
                forecast_3h_data = get_forecast_3h()
                (
                    forecast_3h_weather_temp,
                    forecast_3h_weather_pressure,
                    forecast_3h_weather_humidity,
                    forecast_3h_weather_desc,
                    forecast_3h_weather_main,  # This is not used in this class
                ) = forecast_3h_weather(forecast_3h_data)

                forecast_3h = self._read_forecast_3h(
                    forecast_3h_weather_temp,
                    forecast_3h_weather_pressure,
                    forecast_3h_weather_humidity,
                    forecast_3h_weather_desc,
                )

                # 6 hours forecast
                forecast_6h_data = get_forecast_6h()
                (
                    forecast_6h_weather_temp,
                    forecast_6h_weather_pressure,
                    forecast_6h_weather_humidity,
                    forecast_6h_weather_desc,
                    forecast_6h_weather_main,  # This is not used in this class
                ) = forecast_6h_weather(forecast_6h_data)

                forecast_6h = self._read_forecast_6h(
                    forecast_6h_weather_temp,
                    forecast_6h_weather_pressure,
                    forecast_6h_weather_humidity,
                    forecast_6h_weather_desc,
                )

                # Building the payload to be published via MQTT
                payload = {
                    "device": "RPI-Fields-WS",
                    "indoor_temp": indoor["indoor_temp"],
                    "indoor_pressure": indoor["indoor_pressure"],
                    "indoor_humidity": indoor["indoor_humidity"],
                    "outdoor_temp": outdoor["outdoor_temp"],
                    "outdoor_pressure": outdoor["outdoor_pressure"],
                    "outdoor_humidity": outdoor["outdoor_humidity"],
                    "outdoor_desc": outdoor["outdoor_desc"],
                    "forecast_3h_weather_temp": forecast_3h["forecast_3h_weather_temp"],
                    "forecast_3h_weather_pressure": forecast_3h[
                        "forecast_3h_weather_pressure"
                    ],
                    "forecast_3h_weather_humidity": forecast_3h[
                        "forecast_3h_weather_humidity"
                    ],
                    "forecast_3h_weather_desc": forecast_3h["forecast_3h_weather_desc"],
                    "forecast_6h_weather_temp": forecast_6h["forecast_6h_weather_temp"],
                    "forecast_6h_weather_pressure": forecast_6h[
                        "forecast_6h_weather_pressure"
                    ],
                    "forecast_6h_weather_humidity": forecast_6h[
                        "forecast_6h_weather_humidity"
                    ],
                    "forecast_6h_weather_desc": forecast_6h["forecast_6h_weather_desc"],
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                }
                # Publishing all the data
                self.client.publish(
                    self.MQTT_TOPIC, json.dumps(payload), qos=0, retain=True
                )
                print("MQTT Publish:", payload)

                # Setting up next publishing time
                next_pub = now + self.TELEMETRY_PERIOD_S
            # Add a short delay to avoid high CPU usage
            time.sleep(0.1)
