from sense_hat import SenseHat
import threading
from datetime import datetime
from time import sleep
from controller.weather_handler import (
    get_forecast_3h,
    forecast_3h_weather,
    get_forecast_6h,
    forecast_6h_weather,
)

RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)

FORECAST_HIGH = 20
FORECAST_LOW = 10


# Creating the ButtonListener class to be able to run the main program and the button event at the same time.
class ButtonListener:
    def __init__(self, scroll_speed: 0.1):
        self.sense = SenseHat()
        self.scroll_speed = scroll_speed
        self.running = False
        self.callback = None

    def start(self):
        self.running = True
        threading.Thread(target=self._listen, daemon=True).start()

    def stop(self):
        self.running = False

    def create_button_3h_msg(
        self,
        button_timestamp,
        forecast_3h_weather_temp,
        forecast_3h_weather_pressure,
        forecast_3h_weather_humidity,
        forecast_3h_weather_desc,
    ):
        return (
            f"{button_timestamp} "
            f"Next 3H: {round(forecast_3h_weather_temp,2)}C "
            f"{round(forecast_3h_weather_pressure,2)}hPa "
            f"{round(forecast_3h_weather_humidity,2)}%RH "
            f"{forecast_3h_weather_desc}"
        )

    def create_button_6h_msg(
        self,
        button_timestamp,
        forecast_6h_weather_temp,
        forecast_6h_weather_pressure,
        forecast_6h_weather_humidity,
        forecast_6h_weather_desc,
    ):
        return (
            f"{button_timestamp} "
            f"Next 6H: {round(forecast_6h_weather_temp,2)}C "
            f"{round(forecast_6h_weather_pressure,2)}hPa "
            f"{round(forecast_6h_weather_humidity,2)}%RH "
            f"{forecast_6h_weather_desc}"
        )

    def forecast_colouring_threshold(self, thershold_temp):
        if thershold_temp >= FORECAST_HIGH:
            return RED
        elif thershold_temp <= FORECAST_LOW:
            return BLUE
        else:
            return GREEN

    def _listen(self):
        while self.running:
            try:
                # Listening to button events
                for event in self.sense.stick.get_events():
                    if event.action == "pressed" and event.direction == "middle":
                        print(f"\nThe button was pressed\n")
                        button_timestamp = datetime.now().strftime("%H:%M:%S")

                        # If the button was pressed first the Pi will display the Forecast for the next 3 hours
                        try:
                            # Getting the 3H forecast data from OpenWeather
                            forecast_3h_data = get_forecast_3h()
                            (
                                forecast_3h_weather_temp,
                                forecast_3h_weather_pressure,
                                forecast_3h_weather_humidity,
                                forecast_3h_weather_desc,
                                forecast_3h_weather_main,
                            ) = forecast_3h_weather(forecast_3h_data)
                            button_3h_msg = self.create_button_3h_msg(
                                button_timestamp,
                                forecast_3h_weather_temp,
                                forecast_3h_weather_pressure,
                                forecast_3h_weather_humidity,
                                forecast_3h_weather_desc,
                            )

                            # Defining the colour of the message for the Pi's display
                            forecast_colour = self.forecast_colouring_threshold(
                                forecast_3h_weather_temp
                            )

                            self.sense.show_message(
                                button_3h_msg,
                                text_colour=forecast_colour,
                                scroll_speed=self.scroll_speed,
                            )

                            # After the next 3H Forecast the Pi will also display the Forecast for the next 6 hours

                            # Getting the 6H forecast data from OpenWeather
                            forecast_6h_data = get_forecast_6h()
                            (
                                forecast_6h_weather_temp,
                                forecast_6h_weather_pressure,
                                forecast_6h_weather_humidity,
                                forecast_6h_weather_desc,
                                forecast_6h_weather_main,
                            ) = forecast_6h_weather(forecast_6h_data)
                            button_6h_msg = self.create_button_6h_msg(
                                button_timestamp,
                                forecast_6h_weather_temp,
                                forecast_6h_weather_pressure,
                                forecast_6h_weather_humidity,
                                forecast_6h_weather_desc,
                            )

                            # Defining the colour of the message for the Pi's display
                            forecast_colour = self.forecast_colouring_threshold(
                                forecast_6h_weather_temp
                            )

                            self.sense.show_message(
                                button_6h_msg,
                                text_colour=forecast_colour,
                                scroll_speed=self.scroll_speed,
                            )
                        except Exception as e:
                            print(f"Error receiving forecast data: {e}")

            except Exception as e:
                # Printing error message if there is an error
                print(f"Error receiving data: {e}")
        print("Button Listener stopped.")
