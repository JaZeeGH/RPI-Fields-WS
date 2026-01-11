import os
import requests

# LAT and LONG have been hard coded for the project. If a GPS sensor is added to the Pi this can be imported from the sensor
LAT = os.getenv("DEVICE_LAT")
LON = os.getenv("DEVICE_LON")

# Getting current Outdoor Weather Data from OpenWeather API
def get_current_weather(timeout=10):
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY is not set in the environment.")

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"lat": LAT, "lon": LON, "units": "metric", "appid": api_key}

    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def current_out_weather(data):
    current_out_temp = data.get("main", {}).get("temp")
    current_out_pressure = data.get("main", {}).get("pressure")
    current_out_humidity = data.get("main", {}).get("humidity")
    current_out_desc = (data.get("weather", {})[0]).get("description")

    return (
        current_out_temp,
        current_out_pressure,
        current_out_humidity,
        current_out_desc,
    )


# Getting 3 Hours Outdoor Forecast Data from OpenWeather API
def get_forecast_3h(timeout=10):
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY is not set in the environment.")

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"lat": LAT, "lon": LON, "units": "metric", "appid": api_key}

    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    data = response.json()

    # Taking the first set of the Array as next 3 hours data.
    return data["list"][0]


# Defining the Temperature, Pressure, Humidity and Weather Description for next 3 hours from the OpenWeather array
def forecast_3h_weather(data):
    forecast_3h_weather_temp = data.get("main", {}).get("temp")
    forecast_3h_weather_pressure = data.get("main", {}).get("pressure")
    forecast_3h_weather_humidity = data.get("main", {}).get("humidity")
    forecast_3h_weather_desc = (data.get("weather", {})[0]).get("description")
    forecast_3h_weather_main = (data.get("weather", {})[0]).get("main")

    return (
        forecast_3h_weather_temp,
        forecast_3h_weather_pressure,
        forecast_3h_weather_humidity,
        forecast_3h_weather_desc,
        forecast_3h_weather_main,
    )


# Getting 6 Hours Outdoor Forecast Data from OpenWeather API
def get_forecast_6h(timeout=10):
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY is not set in the environment.")

    url = "https://api.openweathermap.org/data/2.5/forecast"
    params = {"lat": LAT, "lon": LON, "units": "metric", "appid": api_key}

    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    data = response.json()

    # Taking the second set of the Array as next 6 hours data.
    return data["list"][1]


# Defining the Temperature, Pressure, Humidity and Weather Description for next 6 hours from the OpenWeather array
def forecast_6h_weather(data):
    forecast_6h_weather_temp = data.get("main", {}).get("temp")
    forecast_6h_weather_pressure = data.get("main", {}).get("pressure")
    forecast_6h_weather_humidity = data.get("main", {}).get("humidity")
    forecast_6h_weather_desc = (data.get("weather", {})[0]).get("description")
    forecast_6h_weather_main = (data.get("weather", {})[0]).get("main")

    return (
        forecast_6h_weather_temp,
        forecast_6h_weather_pressure,
        forecast_6h_weather_humidity,
        forecast_6h_weather_desc,
        forecast_6h_weather_main,
    )
