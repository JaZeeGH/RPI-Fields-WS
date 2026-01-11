# Raspberry‑Pi Fields Weather Station (RPI-Fields-WS)

Raspberry‑Pi Fields Weather Station (RPI-Fields-WS) is an open-source IoT solution 
for real-time indoor and outdoor weather monitoring using a Raspberry Pi Sense HAT 
and OpenWeather API.

**Highlights**
- Indoor sensing (temperature, pressure, humidity) via Sense HAT
- Outdoor weather data from OpenWeather API
- Flask + Bulma web dashboard for live and historical data
- MQTT integration for real-time data publishing
- Blynk support for remote monitoring and alerts
- JSON(NDJSON)-based logs for historical browsing
- Web App deployed to Render (WebSite available on request)
- Docker Container Image

**Project Graphic**
![Project Graphic](RPI-Fields-WS_ProjectGraphic.png)

---

## Features

- **Indoor readings**: Temperature, Pressure, Humidity (Sense HAT)
- **Outdoor readings**: Temperature, Pressure, Humidity, Weather Description (OpenWeather)
- **LED Matrix Display**: Shows current indoor/outdoor conditions
- **Blynk Web and Mobile Dashboard**: 
  - Integration for Mobile and Web Application
    - Indoor, Outdoor RealTime Data
    - 3-hours Forecast Data
    - 6-hours Forecast Data
    - Remote Control of LED light on RPI
    - Graph for Indoor Temperature Data
  - Push Notification and Email Service on given/preprogrammable thresholds
    - Low Indoor Temperature (under 20 °C)
    - High Indoor Temperature (above 23 °C)
    - Thunderstorm Alert (if 3-hours forecast predicts thunderstorm)
    - Rainy Conditions Alert (if 3-hours forecast predicts rain - only alert)
    - Snow Alert (if 3-hours forecast predicts snow)
- **MQTT Integration**: Subscribes to `/{MQTT_USER_ID}/rpi-ws/sensing` and persists readings
- **Flask Web UI**:
  - **Dashboard**: Latest indoor/outdoor data, 3-hours and 6-hours forecast data
  - **History**: Table view of the historical readings
- **JSON Logs**: JSON file for storage and retrieval of historical data
- **Secure API Keys** via environment variables
- **Cloud Deployment**: Deployed to Render
- **Bulma Components**: Responsive, mobile-friendly dark-theme design
- **Docker Container**: Docker Image is built and runs the application in Docker Container

---

## Repository Layout

```
RPI-Fields-WS/
├── main.py                  # Entry point
├── controller/
│   ├── blynk_handler.py                # Handles Blynk communication
│   ├── button_listener.py              # Handles Sense HAT joystick
│   ├── mqtt_handler.py                 # Publishes data via MQTT
│   ├── weather_handler.py              # Fetches and handles the OpenWeather API data
├── data/                               # Logs of cached data
├── webapp/                             # Web App deployed to Render
│   ├── webapp.py                       # Entry point for Web App Flask app + MQTT client
│   ├── state/                          # Latest state + logs
│   │   ├─ rpi-ws-mqtt.json             # JSON file with overwriting latest state data
│   │   └─ rpi-ws-mqtt-logs.json        # JSON file with appending data for historical data
│   ├── static/
│   │   ├─ raspberry-svgrepo-com.svg    # Favicon
│   ├── templates/                      # Flask, Jinja2 templates and partials (Bulma CSS Framework)
│   │   ├─ partials/
│   │   │  ├─ current_indoor.html
│   │   │  ├─ current_outdoor.html
│   │   │  ├─ forecast_3h.html
│   │   │  ├─ forecast_6h.html
│   │   │  └─ navbar.html
│   │   ├─ index.html                   # Web App Dashboard
│   │   ├─ history.html                 # Web App History view
│   │   ├─ icons/
│   │   │  ├─ humidity.html
│   │   │  ├─ logo.html
│   │   │  ├─ pressure.html
│   │   │  └─ temperature.html
│   └── requirements.txt                # Python dependencies for Web App on Render
├── .dockerignore                       # Ignoring Python local environment and github in container
├── docker-compose.yml                  # Docker Composer to start and run main.py and webapp.py
├── Dockerfile                          # Dockerfile to create the Container
├── README.md                           # Project documentation
├── requirements.txt                    # Python dependencies for Main Project
└── RPI-Fields-WS_ProjectGraphic.png    # Project Graphic in png format

```

---

## System Requirements, Technologies and Installation


### **Prerequisites**

|**List of Tools, Technologies and Equipment to use**                 |
|---------------------------------------------------------------------|
| **Hardware**                                                        |
|    - Raspberry Pi 4 Model B Rev 1.5 (2 GB RAM) - or newer           |
|    - Sense Hat - Sensor for indoor temparture data                  |
|    - WiFi/LAN Router - Providing Internet Access                    |
| **Software/Technologies**                                           |
|    - Debian GNU/Linux 13 (trixie) aarch64 - Raspberry-Pi OS         |
|    - VS Studio Code/VS Codium - IDE                                 |
|    - Python 3.9+                                                    |
|    - Docker Compose                                                 |
|    - Flask - Python web framework                                   |
|    - Paho MQTT - Python client library                              |
|    - HTML - Web development language                                |
|    - Bulma - CSS framework                                          |
| **Accounts and Services**                                           |
|    - Blynk token                                                    |
|    - MQTT broker                                                    |
|    - OpenWeather API key                                            |
|    - Render Account                                                 |
|    - Bulma - CSS framework                                          |


### **Installation**
```bash
git clone https://github.com/JaZeeGH/RPI-Fields-WS.git
cd Raspberry-Pi-Fields-Weather-Station
pip install -r requirements.txt
```

### **Environment Variables**
```bash
export OPENWEATHER_API_KEY="your_api_key"
export BLYNK_AUTH_TOKEN="your_blynk_token"
export MQTT_USER_ID="your_mqtt_user"
export MQTT_BROKER="your_mqtt_broker"
export DEVICE_LAT="your_lat"
export DEVICE_LON="your_lon"
```

---

## Running the Application in Python Virtual Environment

### Running the Main App
```bash
cd ~/PATH_OF_PROJECT_FOLDER
python -m venv .venv
source .venv/bin/activate
python main.py
```
### Running the Web App
```bash
cd ~/PATH_OF_PROJECT_FOLDER/webapp
python webapp.py
```
### Access the Web App Dashboard 
`http://<raspberry-pi-ip>:5000`

---

## Render Deployment
- Use `webapp/requirements.txt` for Render build
- Set environment variables in Render dashboard:
  - MQTT_BROKER
  - MQTT_USER_ID


---

## Running the Application via Docker

### Create .env file in Project Root and save the Environment Variables
```
OPENWEATHER_API_KEY="your_api_key"
BLYNK_AUTH_TOKEN="your_blynk_token"
MQTT_USER_ID="your_mqtt_user"
MQTT_BROKER="your_mqtt_broker"
DEVICE_LAT="your_lat"
DEVICE_LON="your_lon"
```

### Build the Docker Container
```bash
cd ~/PATH_OF_PROJECT_FOLDER
sudo docker compose build
```

### Running the application
```bash
cd ~/PATH_OF_PROJECT_FOLDER
sudo docker compose up -d
```

### Obesrving the application
```bash
cd ~/PATH_OF_PROJECT_FOLDER
sudo docker compose logs -f rpi-fields-main   #logs of main.py
sudo docker compose logs -f rpi-fields-web    #logs of webapp.py
```

### Stopping the application
```bash
cd ~/PATH_OF_PROJECT_FOLDER
sudo docker compose down
```


---  

## Blynk Virtual Pins

- V0: Indoor Temperature
- V1: Indoor Pressure
- V2: Indoor Humidity
- V3: Button Value for LED Light
- V10: Outdoor Temperature
- V11: Outdoor Pressure
- V12: Outdoor Humidity
- V13: Outdoor Weather Description
- V14: 3-hours Forecast Temperature
- V15: 3-hours Forecast Pressure
- V16: 3-hours Forecast Humidity
- V17: 3-hours Forecast Weather Description
- V18: 6-hours Forecast Temperature
- V19: 6-hours Forecast Pressure
- V20: 6-hours Forecast Humidity
- V21: 6-hours Forecast Weather Description


--- 

## Data Storage

- Latest state from MQTT: `webapp/state/rpi-ws-mqtt.json`
- History logs from MQTT: `webapp/state/rpi-ws-mqtt-logs.json` 
  
- **JSON File Structure in WebApp Example**:
    ```json
    {
    "timestamp": "2025-12-28T14:18:08", 
    "device": "RPI-Fields-WS", 
    "indoor_temp": 19.73, 
    "indoor_pressure": 1031.73, 
    "indoor_humidity": 34.63, 
    "outdoor_temp": 7.22, 
    "outdoor_pressure": 1034, 
    "outdoor_humidity": 60, 
    "outdoor_desc": "broken clouds", 
    "forecast_3h_temp": 7.24, 
    "forecast_3h_pressure": 1033, 
    "forecast_3h_humidity": 59, 
    "forecast_3h_desc": "broken clouds", 
    "forecast_6h_temp": 7.81, 
    "forecast_6h_pressure": 1033, 
    "forecast_6h_humidity": 65, 
    "forecast_6h_desc": "broken clouds"
    }
    ```

---  

## Future Development
- **Main App - Optimising Sense Hat Processes**: 
  - Currently, multiple sensing processes are running across main.py, blynk_handler, and mqtt_handler.
  These should be consolidated so that only one handler manages the sensing operations, and its results are shared with the other classes/handlers within the application.

- **Web App - Persistent Log Data Storage**:
  - The Web Application is deployed on Render; however, since it’s hosted on a free tier, the app enters sleep mode after inactivity.
  When reactivated, logs reset to zero. A future solution could involve upgrading the Render plan or exploring alternative cloud-based storage options for log persistence.

- **Main App and Web App - Multiple Users and Multiple Devices**:
  - Both the Main App and Web App could be enhanced to accommodate multiple users and manage multiple devices per user as needed.

- **Web App - Graphs and Analytics**:
  - Once log storage is addressed, the Web App could be expanded with additional pages for historical data analysis. 
  This may include advanced graphs, statistics, and calculations, either through custom development or by leveraging specialized cloud-based services.


---  

## References

- [Build a Weather App in Python Using the OpenWeatherMap API](https://www.c-sharpcorner.com/article/build-a-weather-app-in-python-using-the-openweathermap-api/)
- [How to Fetch Weather Data Using OpenWeather API in Python](https://www.omi.me/blogs/api-guides/how-to-fetch-weather-data-using-openweather-api-in-python)
- [5‑Day / 3‑Hour Forecast endpoint details:](https://openweathermap.org/forecast5)
- [How to Use the Paho MQTT Client in Python](https://www.hivemq.com/blog/mqtt-client-library-paho-python/)
- [Python client for Blynk IoT (blynk-library-python)](https://github.com/vshymanskyy/blynk-library-python)
- [threading — Thread-based parallelism](https://docs.python.org/3/library/threading.html)
- [Working With JSON Data in Python](https://realpython.com/python-json/)
- [Python Built-in Exceptions](https://docs.python.org/3/library/exceptions.html)
- [Python Readlines Function](https://zetcode.com/python/readlines/)
- [json — JSON encoder and decoder](https://docs.python.org/3/library/json.html)
- [Understanding JSON Formats: JSON, JSONL, NDJSON, and More](https://certvanta.com/blog/2025/09/json-formats)
- [response.json() - Python request](https://www.geeksforgeeks.org/python/response-json-python-requests/)
- [HTTP requests and JSON parsing in Python](https://stackoverflow.com/questions/6386308/http-requests-and-json-parsing-in-python)
- [Python's Requests Library (Guide)](https://realpython.com/python-requests/)
- [Jinja Template Designer Documentation](https://jinja.palletsprojects.com/en/stable/templates/)
- [Get lengths of a list in a jinja2 template](https://stackoverflow.com/questions/1465249/get-lengths-of-a-list-in-a-jinja2-template)
- [Bulma Documentation](https://bulma.io/documentation/)
- [Bulma Colors - Hex Equivalents](https://gist.github.com/mfish0005/3d3218dd43fbe50a465712be83826712)
- [Implement Sticky Table Headers/Footers/Columns In Bulma Framework](https://www.cssscript.com/sticky-table-header-footer-column-bulma/)
- [Templates - Flask Documentation](https://flask.palletsprojects.com/en/stable/tutorial/templates/)
- [Docker Compose | Docker Docs](https://docs.docker.com/compose/)
- [Docker Compose Tutorial: Complete Guide to Multi-Container Applications](https://generalistprogrammer.com/tutorials/docker-compose-tutorial-complete-guide)
- [Deploying Flask Applications on Docker with Compose](https://codezup.com/flask-app-deployment-on-docker-compose/)
- [Exclude Files and Folders from Docker Build](https://medium.com/@maheshgaikwad128/exclude-files-and-folders-from-docker-build-using-dockerignore-965550f01aae)
- [Sense HAT Raspberry Pi Documentation](https://www.raspberrypi.com/documentation/accessories/sense-hat.html)
- [RPi3 and Sense Hat. Missing Module](https://forums.balena.io/t/rpi3-and-sense-hat-missing-module/1867)
- [Sense HAT LED matrix i2c protocol](https://forums.raspberrypi.com/viewtopic.php?t=207775)
- [RTIMULib - a versatile C++ and Python 9-dof, 10-dof and 11-dof IMU library](https://github.com/RPi-Distro/RTIMULib)
- [OSError: Cannot detect RPi-Sense FB device](https://forums.raspberrypi.com/viewtopic.php?t=192033)
- [Getting Started With Docker On Raspberry Pi (Full Guide)](https://raspberrytips.com/docker-on-raspberry-pi/)
- [Solving the Externally Managed Environment Error when using Pip](https://pimylifeup.com/python-externally-managed-environment/)
- [pibooth install error, "externally- managed-environment](https://forums.raspberrypi.com/viewtopic.php?t=367098)
- [How to install python libraries in docker file on ubuntu?](https://stackoverflow.com/questions/74432427/how-to-install-python-libraries-in-docker-file-on-ubuntu)
- [How To Write Readme In Github: A Step-By-Step Guide](https://virtualizare.net/devops/how-to-write-readme-in-github.html)
- [Best Practices for Writing README Files for GitHub Projects](https://medium.com/@sidragillani/best-practices-for-writing-readme-files-for-github-projects-fe89f76d0e02)
- [Raspberry Pi IoT Project for README](https://github.com/rajeshwarchowhan1992/raspberry-pi-iot-project)
- [Markdown Syntax – Basic rules and formatting:](https://www.markdownguide.org/basic-syntax/)
- [Creating Great README Files for Your Python Projects](https://realpython.com/readme-python-project/)


---

## LICENSE

**MIT License**

Please see the LICENSE file for details.


---