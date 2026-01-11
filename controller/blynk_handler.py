import BlynkLib, os
from time import time, sleep
from sense_hat import SenseHat
from datetime import datetime
from controller.weather_handler import (
    get_current_weather,
    current_out_weather,
    get_forecast_3h,
    forecast_3h_weather,
    get_forecast_6h,
    forecast_6h_weather,
)
import threading

# Indoor Temperature Alert Thresholds
INDOOR_HIGH = 23
INDOOR_LOW = 20
THERSHOLD_TEMP = 0
THRESHOLD_WEATHER_MAIN = None


# Creating the BlynkHandler class to be able to run the main program and the button events at the same time.
class BlynkHandler:
    def __init__(self, publish_interval=5.0, temp_calibration=0.6):
        # Authorisating the Blynk Token (exported to env) and initialising Blynk
        self.auth = os.getenv("BLYNK_AUTH")
        if not self.auth:
            raise RuntimeError("BLYNK_AUTH is not set in the environment.")
        self.sense = SenseHat()
        self.blynk = BlynkLib.Blynk(self.auth, server="blynk.cloud", port=80)

        # Runtime, Defining Intervals for publishing and temp_calibration(Tweaking the indoor temp like in main as well)
        self.running = False
        self.thread = None
        self.publish_interval = publish_interval
        self.temp_calibration = temp_calibration
        self.last_activity = time()

        # Registering Blynk Handler V0 to V3: temperature, pressure, humidity and button
        @self.blynk.VIRTUAL_WRITE(0)
        def _handle_v0_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(1)
        def _handle_v1_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(2)
        def _handle_v2_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(3)
        def _handle_v3_write(value):
            button_value = value[0]
            self.last_activity = time()
            print(f"Current button value: {button_value}")
            # This will allow the Blynk Dashboard to turn on the LED light(the SenseHat display)
            if button_value == "1":
                self.sense.clear(255, 255, 255)
            else:
                self.sense.clear()

        # Registering Blynk Handler V10 to V21: temperature, pressure, humidity and description
        @self.blynk.VIRTUAL_WRITE(10)
        def _handle_v10_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(11)
        def _handle_v11_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(12)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(13)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(14)
        def _handle_v11_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(15)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(16)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(17)
        def _handle_v11_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(18)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(19)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(20)
        def _handle_v12_write(value):
            self.last_activity = time()

        @self.blynk.VIRTUAL_WRITE(21)
        def _handle_v12_write(value):
            self.last_activity = time()

    # Reading the Measurements from SenseHat returning results rounded to 2 decimals
    def _read_sense(self):
        indoor_temp = round(self.sense.get_temperature() * self.temp_calibration, 2)
        indoor_pressure = round(self.sense.get_pressure(), 2)
        indoor_humidity = round(self.sense.get_humidity(), 2)
        return indoor_temp, indoor_pressure, indoor_humidity

    # Creating Blynk Log Events/Alerts for too low and too high Indoor Temperature
    def threshold_indoor_temp(self, THERSHOLD_TEMP):
        if THERSHOLD_TEMP <= INDOOR_LOW:
            return self.blynk.log_event("low_indoor_temperature")
        elif THERSHOLD_TEMP >= INDOOR_HIGH:
            return self.blynk.log_event("high_indoor_temperature")
        else:
            return self.blynk.log_event("normal_indoor_temperature")

    # Creating Blynk Log Events/Alerts for forecasted main weather description
    def threshold_weather_main_alerts(self, THRESHOLD_WEATHER_MAIN):
        match THRESHOLD_WEATHER_MAIN:
            case "Atmosphere" | "Clouds":
                return None
            case "Thunderstorm":
                return self.blynk.log_event("thunderstorm_alert")
            case "Drizzle" | "Rain":
                return self.blynk.log_event("rainy_conditions_alert")
            case "Snow":
                return self.blynk.log_event("snow_alert")
            case "Clear":
                return None

    # Writing the current readings to Blynk's virtual pins and also getting outdoor readings from API.
    def publish(self):
        # Reading indoor data from SenseHat
        indoor_temp, indoor_pressure, indoor_humidity = self._read_sense()

        # Reading current outdoor data from OpenWeather
        current_weather_data = get_current_weather()
        (
            current_out_temp,
            current_out_pressure,
            current_out_humidity,
            current_out_desc,
        ) = current_out_weather(current_weather_data)

        # Reading next 3H weather forecast data from OpenWeather
        forecast_3h_data = get_forecast_3h()
        (
            forecast_3h_weather_temp,
            forecast_3h_weather_pressure,
            forecast_3h_weather_humidity,
            forecast_3h_weather_desc,
            forecast_3h_weather_main,
        ) = forecast_3h_weather(forecast_3h_data)

        # Reading next 6H weather forecast data from OpenWeather
        forecast_6h_data = get_forecast_6h()
        (
            forecast_6h_weather_temp,
            forecast_6h_weather_pressure,
            forecast_6h_weather_humidity,
            forecast_6h_weather_desc,
            forecast_6h_weather_main,
        ) = forecast_6h_weather(forecast_6h_data)

        try:
            self.blynk.virtual_write(0, indoor_temp)
            self.blynk.virtual_write(1, indoor_pressure)
            self.blynk.virtual_write(2, indoor_humidity)
            self.blynk.virtual_write(10, current_out_temp)
            self.blynk.virtual_write(11, current_out_pressure)
            self.blynk.virtual_write(12, current_out_humidity)
            self.blynk.virtual_write(13, current_out_desc)
            self.blynk.virtual_write(14, forecast_3h_weather_temp)
            self.blynk.virtual_write(15, forecast_3h_weather_pressure)
            self.blynk.virtual_write(16, forecast_3h_weather_humidity)
            self.blynk.virtual_write(17, forecast_3h_weather_desc)
            self.blynk.virtual_write(18, forecast_6h_weather_temp)
            self.blynk.virtual_write(19, forecast_6h_weather_pressure)
            self.blynk.virtual_write(20, forecast_6h_weather_humidity)
            self.blynk.virtual_write(21, forecast_6h_weather_desc)

            # Running Blynk Log Events/Alerts for too low and too high Indoor Temperature
            THERSHOLD_TEMP = indoor_temp
            self.threshold_indoor_temp(THERSHOLD_TEMP)

            # Running Blynk Log Events/Alerts for forecasted main weather description
            THRESHOLD_WEATHER_MAIN = forecast_3h_weather_main
            self.threshold_weather_main_alerts(THRESHOLD_WEATHER_MAIN)

            iso_timestamp = datetime.now().isoformat(timespec="seconds")
            print(
                f"\n{iso_timestamp} | Blynk: Temperature:{indoor_temp}°C  Pressure:{indoor_pressure}hPa  Humidity:{indoor_humidity}%  OutTemperature:{current_out_temp:.2f}°C  OutPressure:{current_out_pressure:.2f}hPa  OutHumidity:{current_out_humidity:.2f}%  OutDesc:{current_out_desc}  3HTemperature:{forecast_3h_weather_temp:.2f}°C  3HPressure:{forecast_3h_weather_pressure:.2f}hPa  3HHumidity:{forecast_3h_weather_humidity:.2f}%  3HDesc:{forecast_3h_weather_desc}  6HTemperature:{forecast_6h_weather_temp:.2f}°C  6HPressure:{forecast_6h_weather_pressure:.2f}hPa  6HHumidity:{forecast_6h_weather_humidity:.2f}%  6HDesc:{forecast_6h_weather_desc}\n"
            )
        except Exception as e:
            print(f"Error publishing data: {e}")

    # Starting the Blynk Thread so it can run with the other threads together.
    def start(self):
        self.running = True
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self):
        self.running = False

    # Blynk loop to keep the Blynk connection alive and process events
    def _run(self):
        next_publish = time()
        while self.running:
            try:
                self.blynk.run()

                # Publishing the data to Blynk periodically not to overuse the available messages.
                now = time()
                if now >= next_publish:
                    self.publish()
                    next_publish = now + self.publish_interval

                # Add a short delay to avoid high CPU usage
                sleep(2)
            except Exception as e:
                # Printing error message if there is an error
                print(f"Error receiving data: {e}")
        print("Blynk Handler stopped.")
