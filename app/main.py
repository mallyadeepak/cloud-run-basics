import time
import os
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    """
    Entry endpoint.
    Shows Cloud Run injected metadata.
    """
    return {
        "message": "Hello from Cloud Run 👋",
        "service": os.getenv("K_SERVICE"),
        "revision": os.getenv("K_REVISION"),
        "instance": os.getenv("HOSTNAME")
    }

@app.get("/work")
def do_work(seconds: int = 2):
    """
    Simulates stateless work.
    Each request is independent.
    """
    time.sleep(seconds)
    return {
        "status": "completed",
        "worked_for_seconds": seconds
    }
