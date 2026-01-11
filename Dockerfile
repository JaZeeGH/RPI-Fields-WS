# Used Ubuntu because it contained packages for Sense-Hat and Python
FROM ubuntu:24.04

USER root
# System packages for Python and Sense-Hat
RUN apt-get update \
 && apt-get install -y \
      python3 python3-pip python3-venv \
      python3-sense-hat python3-rtimulib 

# Create and enable virtual environment, loading system-site-packages eg. for RTIMUlib
ENV PATH="/opt/env/bin:$PATH"
RUN python3 -m venv /opt/env --system-site-packages

# Non-root user and working dir
WORKDIR /app

# Install Python deps for the Project from the root requirements.txt
COPY requirements.txt .
RUN pip3 install -r requirements.txt

# Copy application source
COPY . /app

EXPOSE 5000

# It will first run the Web App but compose file will start the main.py as well
CMD ["python3", "/app/webapp/webapp.py"]
