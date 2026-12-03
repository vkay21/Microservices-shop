# Microservices-shop

Food-delivery app built as three microservices, each with its own database,
running on Docker Compose and Kubernetes (Minikube).

| Service | Folder | Database | Local port |
|---|---|---|---|
| User Service | `services/user-service` | PostgreSQL | 8001 |
| Restaurant Service | `services/restaurant-service` | MongoDB | 8002 |
| Order Service | `services/order-service` | PostgreSQL | 8003 |

## Run with Docker Compose

```bash
cp .env.example .env          # then change the passwords
docker compose up --build -d
./scripts/smoke-test.sh       # log in -> browse -> order, end to end
```

API docs: http://localhost:8001/docs, http://localhost:8002/docs, http://localhost:8003/docs

## Run on Kubernetes

See [k8s/app/README.md](k8s/app/README.md).

## Tests

```bash
cd services/<service> && pip install -r requirements-dev.txt && pytest -q
```

More documentation is in [docs/](docs/README.md); the architecture, API
contracts and order sequence diagram are in [docs/architecture.md](docs/architecture.md).
