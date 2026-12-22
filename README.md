# DevOps Task Tracker

Course: DevOps for Cloud Computing (CSC418), Lab Terminal Examination
Student: Hadeeq Ahmed, FA23-BSE-205

A three-tier task manager. Tasks can be added, edited, completed, deleted, searched and filtered, and each has a priority and an optional due date. It continues the mid-term project, where the pages and the server were one Flask application.

## Architecture

```
Browser -> frontend (nginx, port 80) -> backend (Flask API, port 5000) -> database (PostgreSQL, port 5432)
              pages, and forwards /api/      /api/tasks, /api/status          data kept in a volume
```

Only the frontend is reachable from outside. The backend and database are reachable only inside the Docker network or the Kubernetes cluster.

## Files

| Path | Purpose |
|---|---|
| `frontend/` | HTML, CSS and JavaScript pages, nginx configuration, Dockerfile |
| `backend/` | Flask REST API, Dockerfile |
| `database/` | PostgreSQL image with the table definition, Dockerfile |
| `docker-compose.yml` | Runs the three services with a shared network and a data volume |
| `k8s/kind-config.yaml` | Definition of the local Kubernetes cluster |
| `k8s/app/` | Kubernetes Deployments, StatefulSet and Services |
| `tests/` | Selenium tests (`test_ui.py`) and API tests (`test_api.py`) |
| `.github/workflows/ci-cd.yml` | Pipeline: build, test, push to Docker Hub, deploy to Kubernetes |

## Run with Docker Compose

Copy `.env.example` to `.env` and set a password, then:

```
docker compose up -d --build --wait
```

Open http://127.0.0.1:8080. `docker compose down` stops it and keeps the data.

## Run on Kubernetes

```
kind create cluster --config k8s/kind-config.yaml --wait 180s
kubectl create secret generic db-secret --from-env-file=.env
kubectl apply -f k8s/app
kubectl get pods,svc
```

Open http://127.0.0.1:8081.

## Run the tests

Google Chrome must be installed and the application must be running.

```
pip install -r tests/requirements.txt
pytest tests -v --html=reports/report.html --self-contained-html
```

The tests use http://127.0.0.1:8080. Set the `BASE_URL` environment variable to test another address.

## Pipeline

| Event | Stages that run |
|---|---|
| Pull request to `main` | Build, test |
| Push or merge to `main` | Build, test, push images to Docker Hub, deploy to Kubernetes |

The deploy stage creates a Kubernetes cluster on the GitHub runner, deploys the images built from that commit and checks that the API reaches the database. That cluster is deleted when the run ends.

The repository needs two Actions secrets: `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN`.
