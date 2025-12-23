# Cloud Run Basics

This repository demonstrates how Google Cloud Run works using a minimal
containerized HTTP service.

---

## What is Cloud Run?

Cloud Run is a fully managed, serverless platform that runs **stateless HTTP containers**.
You deploy a container image, and Google manages:
- Servers
- Scaling
- HTTPS
- Billing per request

---

## How This Repo Works

- FastAPI app exposes HTTP endpoints
- Docker image packages the app
- Cloud Run runs the container
- Requests scale automatically
- No servers or VMs to manage

---

## Run Locally

```bash
docker build -t cloud-run-basics .
docker run -p 8080:8080 cloud-run-basics