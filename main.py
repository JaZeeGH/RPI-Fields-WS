#!/usr/bin/env python3
import os, time, json, sys
from sense_hat import SenseHat
from datetime import datetime
from controller.button_listener import ButtonListener
from controller.blynk_handler import BlynkHandler
from controller.weather_handler import get_current_weather, current_out_weather
from controller.mqtt_handler import MQTT_Handler

# Configuration
SCROLL_SPEED = 0.1  # Defining the speed of the text scrolling on the Pi's Display
TEMP_CALIBRATION = (
    0.6  # Tweaking the indoor temp. as the Sensor is too close to the Pi's board
)

# Indoor Colour Thresholds
INDOOR_HIGH = 23
INDOOR_LOW = 20  # Changed 17°C to 20°C for simpler test purposes

# Outdoor Colour Thresholds
OUTDOOR_HIGH = 20
OUTDOOR_LOW = 10

GREEN = (0, 255, 0)  # RGB for green
RED = (255, 0, 0)  # RGB for red
BLUE = (0, 0, 255)  # RGB for blue
WHITE = (255, 255, 255)  # RGB for white

sense = SenseHat()
sense.clear()

# Use os to set up base and data folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # get current directory
DATA_DIR = os.path.join(BASE_DIR, "data")  # set data directory path
os.makedirs(DATA_DIR, exist_ok=True)  # create data directory if it doesn't exist
DATA_PATH = os.path.join(DATA_DIR, "rpi-fields-ws_data.json")  # set data path


# Reading the Measurements from SenseHat
def read_sensors():
    sense = SenseHat()
    sense.clear()

    pi_temp = sense.get_temperature() * TEMP_CALIBRATION
    pi_pressure = sense.get_pressure()  # Leaving pressure as normal measurement
    pi_humidity = sense.get_humidity()  # Leaving humidity as normal measurement
    return pi_temp, pi_pressure, pi_humidity


# Creating the Text to show on the RPI's display for Indoor Measurements
def create_indoor_msg(time_only, pi_temp, pi_pressure, pi_humidity):
    return (
        f"{time_only} "
        f"In: {round(pi_temp,2)}C "
        f"{round(pi_pressure,2)}hPa "
        f"{round(pi_humidity,2)}%RH "
    )


# Creating the Text to show on the RPI's display for Outdoor Measurements
def create_outdoor_msg(
    current_out_temp, current_out_pressure, current_out_humidity, current_out_desc
):
    return (
        f"Out: {round(current_out_temp,2)}C "
        f"{round(current_out_pressure,2)}hPa "
        f"{round(current_out_humidity,2)}%RH "
        f"{current_out_desc}"
    )


# Threshold Rules for too cold, too hot, blinking LED Alert and coloring the Text Message accordingly.
def indoor_coloring_threshold(pi_temp):
    if pi_temp >= INDOOR_HIGH:
        for _ in range(10):
            sense.clear(WHITE)
            time.sleep(0.2)
            sense.clear()
            time.sleep(0.2)
        return RED
    elif pi_temp <= INDOOR_LOW:
        for _ in range(10):
            sense.clear(WHITE)
            time.sleep(0.2)
            sense.clear()
            time.sleep(0.2)
        return BLUE
    else:
        return GREEN


def outdoor_colouring_threshold(current_out_temp):
    if current_out_temp >= OUTDOOR_HIGH:
        return RED
    elif current_out_temp <= OUTDOOR_LOW:
        return BLUE
    else:
        return GREEN


# Defining how to save the data from the entries created when capturing measurement.
def save_data(entry):
    line = json.dumps(entry)
    try:
        with open(DATA_PATH, "a") as f:
            f.write(line + "\n")
        print("Saved data:", entry)
    except Exception as e:
        print("Failed to save data:", e)


# The real entry point
def main():
    # Starting the Button Listener here.
    listener = ButtonListener(scroll_speed=SCROLL_SPEED)
    listener.start()
    print("ButtonListener started")

    # Starting the Blynk Handler here.
    handler = BlynkHandler()
    handler.sense.clear()
    handler.start()
    # Add as sort delay otherwise SenseHat might be busy to provide readings to display.
    time.sleep(2)

    mqtthandler = MQTT_Handler()
    mqtthandler.start()
    time.sleep(2)

    try:
        while True:
            # Defining the time format used for the timestamp showing with the read data
            timestamp = datetime.now()
            iso_timestamp = timestamp.isoformat(timespec="seconds")
            time_only = timestamp.strftime("%H:%M:%S")
            # Reading the Sense Hat sensors for the current measurements
            pi_temp, pi_pressure, pi_humidity = read_sensors()

            # Taking the outdoor current data from the API via weather_handler
            current_weather_data = get_current_weather()
            (
                current_out_temp,
                current_out_pressure,
                current_out_humidity,
                current_out_desc,
            ) = current_out_weather(current_weather_data)

            # Printing the Text into the terminal
            print(
                f"\n{iso_timestamp} | Displayed: InTemperature:{pi_temp:.2f}°C  InPressure:{pi_pressure:.2f}hPa  InHumidity:{pi_humidity:.2f}%  OutTemperature:{current_out_temp:.2f}°C  OutPressure:{current_out_pressure:.2f}hPa  OutHumidity:{current_out_humidity:.2f}%  OutDesc:{current_out_desc}\n"
            )

            # Defining colour as per the Threshold have been set for Indoor
            colour = indoor_coloring_threshold(pi_temp)
            # Creating the message using the create_indoor_msg definition
            indoor_msg = create_indoor_msg(time_only, pi_temp, pi_pressure, pi_humidity)
            # Scroll the indoor message on the Sense Hat Display
            sense.show_message(
                indoor_msg, text_colour=colour, scroll_speed=SCROLL_SPEED
            )

            # Defining colour as per the Threshold have been set for Outdoor
            colour = outdoor_colouring_threshold(current_out_temp)
            # Creating the message using the create_outdoor_msg definition
            outdoor_msg = create_outdoor_msg(
                current_out_temp,
                current_out_pressure,
                current_out_humidity,
                current_out_desc,
            )

            # Scroll the indoor message on the Sense Hat Display
            sense.show_message(
                outdoor_msg, text_colour=colour, scroll_speed=SCROLL_SPEED
            )

            # Creating the entry for the JSON file to save
            entry = {
                "timestamp": iso_timestamp,
                "indoor_temperature": round(pi_temp, 2),
                "indoor_pressure": round(pi_pressure, 2),
                "indoor_humidity": round(pi_humidity, 2),
                "outdoor_temperature": round(current_out_temp, 2),
                "outdoor_pressure": round(current_out_pressure, 2),
                "outdoor_humidity": round(current_out_humidity, 2),
                "outdoor_description": (current_out_desc),
            }
            save_data(entry)

            # The program sleeps for 600 seconds to make measurement only approx. every 10 minutes
            time.sleep(600)

    except KeyboardInterrupt:
        # Clear the display and exit with exit message if the keyboard quits the program
        try:
            sense.clear()
        except Exception:
            pass
        print("Exiting.")
        sys.exit(0)


# Entry point: run main() as this file is executed directly
if __name__ == "__main__":
    main()
