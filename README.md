# Microservices Shop

A food-delivery application built using three independent microservices. Each service has its own database and communicates with other services through REST APIs.

The project demonstrates containerization, Kubernetes orchestration, automated CI/CD, application monitoring, centralized logging, and Kubernetes security.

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

Open http://localhost:8080 to sign up, browse restaurants, place orders and
track them. The header shows a live status light for each service, and the
Activity panel lists every request and which service answered it.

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
