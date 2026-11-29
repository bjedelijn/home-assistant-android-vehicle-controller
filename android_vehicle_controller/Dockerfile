FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends adb && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir paho-mqtt==2.1.0
COPY controller.py /controller.py
ENV HOME=/data
CMD ["python", "-u", "/controller.py"]
