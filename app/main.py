import os
import socket

from fastapi import FastAPI

app = FastAPI(title="Kubernetes DevOps POC")

APP_ENV = os.getenv("APP_ENV", "local")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


@app.get("/")
def home():
    return {
        "application": "Python Kubernetes POC",
        "environment": APP_ENV,
        "version": APP_VERSION,
        "hostname": socket.gethostname(),
        "status": "Running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def ready():
    return {"status": "ready"}