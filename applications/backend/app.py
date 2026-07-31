from fastapi import FastAPI
from prometheus_client import Counter, generate_latest
from fastapi.responses import Response
import time
import logging

app = FastAPI(
    title="Employee Monitoring API",
    description="Application monitored by Autonomous Cloud Operations Platform"
)

logging.basicConfig(level=logging.INFO)

REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total API Requests"
)


employees = [
    {
        "id": 1,
        "name": "John Smith",
        "department": "Cloud Engineering"
    },
    {
        "id": 2,
        "name": "Sarah Johnson",
        "department": "DevOps"
    }
]


@app.get("/")
def home():
    return {
        "message": "Autonomous Cloud Operations Platform API Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/employees")
def get_employees():
    REQUEST_COUNT.inc()
    logging.info("Employee list requested")
    return employees


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type="text/plain"
    )
