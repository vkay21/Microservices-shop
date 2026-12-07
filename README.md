# Microservices Shop

A food-delivery application built using three independent microservices. Each service has its own database and communicates with other services through REST APIs.

The project demonstrates containerization, Kubernetes orchestration, automated CI/CD, application monitoring, centralized logging, and Kubernetes security.

## Quick Start: Open the App

The app is called **OrderUp**. It opens in a browser at **http://localhost:8080**,
whichever way you run it.

### Option A: Docker Compose (simplest)

```bash
git clone https://github.com/vkay21/Microservices-shop.git
cd Microservices-shop
cp .env.example .env               # then change the passwords and tokens in .env
docker compose up --build -d
docker compose ps                  # wait until all 7 containers show "healthy"
```

Open **http://localhost:8080**.

### Option B: Kubernetes

Build the four images (Docker Desktop Kubernetes uses them directly):

```bash
docker build -t user-service:1.0 ./services/user-service
docker build -t restaurant-service:1.0 ./services/restaurant-service
docker build -t order-service:1.0 ./services/order-service
docker build -t web:1.0 ./services/web
```

On **Minikube**, also load them into the cluster:

```bash
minikube image load user-service:1.0
minikube image load restaurant-service:1.0
minikube image load order-service:1.0
minikube image load web:1.0
```

Create the Secret from `.env`, deploy, and open the app:

```bash
kubectl apply -f k8s/app/namespace.yaml
kubectl create secret generic app-secrets --from-env-file=.env -n microservices-shop
kubectl apply -k k8s/app
kubectl get pods -n microservices-shop          # wait until all 7 pods are 1/1 Running
kubectl port-forward -n microservices-shop svc/web 8080:80
```

Keep the port-forward running and open **http://localhost:8080**.
Full details: [Kubernetes Application Guide](k8s/app/README.md).

### Using the app

1. **Create account**, then sign in. Handled by the User Service.
2. **Add a restaurant** (left panel). Menu format is one dish per line, `name, price`, for example `Jerk chicken, 10.00`. Saved in MongoDB by the Restaurant Service.
3. Use **+** to pick dishes and click **Place order**. The Order Service checks you with the User Service and prices the order with the Restaurant Service.
4. In **My orders**, move the order along: placed → preparing → out for delivery → delivered, or cancel it.
5. Click **Close restaurant** or **mark sold out**, then try to order again. The order is refused (HTTP 409).

The header shows a live status light for each service. The **Activity** panel
lists every request and which service answered it.

| Problem | Fix |
|---|---|
| Page does not load | Check `docker compose ps` or `kubectl get pods -n microservices-shop`; on Kubernetes, the port-forward must still be running |
| A status light is red | That service is down: `docker compose logs <service>` or `kubectl logs deploy/<service> -n microservices-shop` |
| "Check this menu line" | Use `name, price` with a plain number, such as `Suya, 8.00` (no `$`) |
| Kubernetes pod shows `ErrImagePull` | Build the images with the `:1.0` tags above; on Minikube, `minikube image load` them |

## 1. Microservices Architecture

| Service | Folder | Database | Local Port |
|---|---|---|---|
| User Service | `services/user-service` | PostgreSQL | 8001 |
| Restaurant Service | `services/restaurant-service` | MongoDB | 8002 |
| Order Service | `services/order-service` | PostgreSQL | 8003 |
| Web front end | `services/web` | none | 8080 |

Each service has its own responsibility and database.

- **User Service:** User registration, authentication, and profiles.
- **Restaurant Service:** Restaurant information, menus, and price quotes.
- **Order Service:** Order creation, retrieval, and status management.
- **Web front end:** A single page served by nginx. It forwards `/api/*` to the three services by name, so the browser only talks to one address.

## 2. Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI, REST APIs |
| Databases | PostgreSQL, MongoDB |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes, Docker Desktop Kubernetes |
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry (GHCR) |
| Monitoring | Prometheus, Grafana |
| Logging | Loki, Grafana Alloy |
| Security | Kubernetes RBAC, ServiceAccounts, Secrets, NetworkPolicies |
| Testing | Pytest, API and End-to-End Testing |

## 3. Run with Docker Compose

### Prerequisites

- Docker
- Docker Compose

### Start the application

```bash
cp .env.example .env
```

Update the required environment variables and passwords in `.env`.

Start all services:

```bash
docker compose up --build -d
```

Run the smoke test:

```bash
./scripts/smoke-test.sh
```

### Web front end

Open http://localhost:8080. See [Using the app](#using-the-app).

### API Documentation

After starting the services, access their interactive Swagger documentation:

- User Service: http://localhost:8001/docs
- Restaurant Service: http://localhost:8002/docs
- Order Service: http://localhost:8003/docs

### Stop the application

To stop the application and remove the Docker Compose containers and network:

```bash
docker compose down
```

**Note:** This command preserves named database volumes, so your data remains available if you start the application again.

To remove containers, network, and named volumes (permanently deleting the stored database data):

```bash
docker compose down -v
```

## 4. Kubernetes Deployment

The project includes Kubernetes manifests for deploying the microservices and their supporting resources.

The local Kubernetes environment used for project validation is Docker Desktop Kubernetes.

For deployment instructions, see:

- [Kubernetes Application Guide](k8s/app/README.md)

## 5. Testing

Automated tests are implemented using Pytest.

The project includes:

- Unit testing
- Integration testing
- End-to-end testing
- Inter-service communication validation

Run tests from an individual service directory:

```bash
cd services/<service>
pip install -r requirements-dev.txt
pytest -q
```

Replace `<service>` with `user-service`, `restaurant-service`, or `order-service`.

See [Testing Strategy](docs/testing-strategy.md) for additional details.

## 6. CI/CD Pipeline

GitHub Actions automates testing and Docker image building for all three microservices.

Workflow files:

- `.github/workflows/user-service-ci.yml`
- `.github/workflows/other-services-ci.yml`

The pipelines run automated tests and build container images.

On pushes to the `main` branch, successful workflows publish images to GitHub Container Registry (GHCR).

Published images:

- `ghcr.io/vkay21/microservices-shop`
- `ghcr.io/vkay21/microservices-shop-restaurant-service`
- `ghcr.io/vkay21/microservices-shop-order-service`

## 7. Monitoring

The project uses Prometheus and Grafana to monitor application and Kubernetes metrics.

Monitoring includes:

- Prometheus target health
- Kubernetes CPU and memory usage
- Pod status and availability
- Application CPU and memory usage
- HTTP request rates
- Average HTTP request duration
- HTTP error rates

See [Monitoring Implementation](docs/monitoring-implementation.md).

## 8. Centralized Logging

Loki and Grafana Alloy collect and centralize Kubernetes logs.

Application logs from the User, Restaurant, and Order Services can be explored through Grafana.

See [Logging Implementation](docs/logging-implementation.md).

## 9. Security

The project implements several Kubernetes security controls:

- Namespace-scoped RBAC permissions
- Developer read-only ServiceAccount
- Dedicated User Service ServiceAccount
- Disabled automatic ServiceAccount token mounting for the User Service
- Kubernetes Secrets for sensitive configuration
- NetworkPolicy manifests for database access restrictions

**NetworkPolicy limitation:** The current Docker Desktop Kubernetes environment uses Kindnet. NetworkPolicy manifests are configured and deployed, but effective NetworkPolicy enforcement has not been verified in this environment.

See:
- [RBAC Implementation](docs/rbac-implementation.md)
- [Network Policy Implementation](docs/network-policy-implementation.md)
- [Security Requirements](docs/security-requirements.md)

## 10. Additional Documentation

| Document | Description |
|---|---|
| [Architecture](docs/architecture.md) | System architecture, APIs, and service communication |
| [Deployment Guide](docs/deployment-guide.md) | CI/CD and container image publishing |
| [Testing Strategy](docs/testing-strategy.md) | Testing approach and validation |
| [Monitoring Implementation](docs/monitoring-implementation.md) | Prometheus and Grafana |
| [Logging Implementation](docs/logging-implementation.md) | Loki and Alloy |
| [RBAC Implementation](docs/rbac-implementation.md) | Kubernetes role-based access control |
| [Network Policy Implementation](docs/network-policy-implementation.md) | NetworkPolicy configuration |
| [Troubleshooting](docs/troubleshooting.md) | Common troubleshooting commands |

---

**Project:** Microservices Shop
**Repository:** https://github.com/vkay21/Microservices-shop
