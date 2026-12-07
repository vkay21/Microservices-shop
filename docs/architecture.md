# Microservices Architecture and API Contracts

## 1. Project Overview

Microservices Shop is a food-delivery application built as three small
services. Each service has one job and owns its own database; services
never read another service's database and only talk over REST/HTTP.

| Service | Job | Database | Local port |
|---|---|---|---|
| User Service | Sign up, log in, profiles | PostgreSQL (`users`) | 8001 |
| Restaurant Service | Restaurants, menus, price quotes | MongoDB (`restaurants`) | 8002 |
| Order Service | Places and stores orders | PostgreSQL (`orders`) | 8003 |

Using PostgreSQL for relational data (users, orders) and MongoDB for
documents (a restaurant with its menu nested inside) is polyglot persistence.

```mermaid
flowchart LR
    C[Customer<br/>browser] -->|HTTP :8080| W[Web front end<br/>nginx]
    W -->|/api/users| U[User Service]
    W -->|/api/restaurants| R[Restaurant Service]
    W -->|/api/orders| O[Order Service]
    O -->|GET /users/id<br/>check customer| U
    O -->|POST /restaurants/id/quote<br/>price the order| R
    U --> UDB[(PostgreSQL<br/>users)]
    R --> RDB[(MongoDB<br/>restaurants)]
    O --> ODB[(PostgreSQL<br/>orders)]
```

The web front end (`services/web`) is a single page served by nginx on port
8080. nginx forwards `/api/users`, `/api/restaurants` and `/api/orders` to the
services by their DNS names and strips any `X-Internal-Service-Token` header a
browser sends, so only the Order Service can call `GET /users/{id}`.

## 2. Common Design

- Framework: FastAPI, request validation with Pydantic
- Containers: multistage Dockerfile, non-root user (uid 10001), `/health` health check
- Metrics: `/metrics` on every service (Prometheus FastAPI Instrumentator)
- Authentication: JWT Bearer tokens issued by the User Service (bcrypt-hashed passwords).
  The Order Service checks the same tokens with the shared `JWT_SECRET`.
- Service discovery: services call each other by name, for example
  `http://user-service:8000`. Docker Compose and Kubernetes DNS resolve the name.
  The URLs are configurable (`USER_SERVICE_URL`, `RESTAURANT_SERVICE_URL`).

## 3. User Service API

| Method | Endpoint | Purpose | Authentication |
|---|---|---|---|
| GET | /health | Check application and database health | Not required |
| POST | /users/register | Register a new user | Not required |
| POST | /users/login | Authenticate a user, returns a JWT | Not required |
| GET | /users/me | Retrieve logged-in user profile | Required |
| PUT | /users/me | Update logged-in user profile | Required |
| GET | /users/{user_id} | Retrieve user by ID; used by the Order Service | Not required in current implementation |
| GET | /metrics | Expose Prometheus metrics | Not required |

Schemas: `UserCreate` (email, full_name 1-255, password 6-72), `UserLogin`,
`UserUpdate` (full_name), `UserOut` (id, email, full_name, created_at; never the password),
`Token` (access_token, token_type).

## 4. Restaurant Service API

Each restaurant is one MongoDB document with its menu stored inside it.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Check application and MongoDB health |
| POST | /restaurants | Add a restaurant (optionally with a menu) |
| GET | /restaurants | List; filter with `?cuisine=` and `?open=true` |
| GET | /restaurants/{id} | One restaurant and its menu |
| PATCH | /restaurants/{id} | Change details or open/close the restaurant |
| DELETE | /restaurants/{id} | Remove a restaurant |
| POST | /restaurants/{id}/menu | Add a dish |
| PATCH | /restaurants/{id}/menu/{item_id} | Change a dish's name or price, or mark it sold out |
| POST | /restaurants/{id}/quote | Price an order; called by the Order Service |
| GET | /metrics | Prometheus metrics |

Quote rules: the restaurant must be open (else 409), every dish must exist
(else 400) and be available (else 409). The response lists each line's
unit price, quantity and line total, plus the order total.

## 5. Order Service API

All order endpoints need the customer's JWT. Customers only see their own orders.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Check application and database health |
| POST | /orders | Place an order: `{restaurant_id, items: [{item_id, quantity}]}` |
| GET | /orders | My orders, newest first |
| GET | /orders/{id} | One of my orders with its items |
| PATCH | /orders/{id}/status | Move the order along its status flow |
| GET | /metrics | Prometheus metrics |

Status flow: `placed → preparing → out_for_delivery → delivered`.
An order can be `cancelled` while it is `placed` or `preparing`.
Any other change returns 409.

Tables: `orders` (id, user_id, restaurant_id, restaurant_name, status, total,
created_at) and `order_items` (order_id, item_id, name, unit_price, quantity,
line_total). Prices are copied from the quote, so later menu changes do not
alter past orders.

## 6. How an Order Works (sequence)

```mermaid
sequenceDiagram
    actor C as Customer
    participant U as User Service
    participant R as Restaurant Service
    participant O as Order Service
    participant DB as Orders DB

    C->>U: POST /users/login
    U-->>C: JWT token
    C->>R: GET /restaurants?open=true
    R-->>C: restaurants and menus
    C->>O: POST /orders (Bearer token)
    O->>O: verify token, read user id
    O->>U: GET /users/{id}
    U-->>O: 200 customer exists
    O->>R: POST /restaurants/{id}/quote
    R-->>O: lines and total (or 409 closed / sold out)
    O->>DB: save order and items
    O-->>C: 201 order placed
```

Errors passed back to the customer: unknown user → 404, restaurant closed
or dish sold out → 409, unknown dish → 400, another service unreachable → 503.

## 7. Security Notes

- Passwords are hashed with bcrypt; responses never include them.
- Invalid or expired tokens return 401; duplicate registration emails return 409.
- Secrets (database passwords, `JWT_SECRET`) come from `.env` locally and Kubernetes Secrets in the cluster; neither is committed to Git.
- `GET /users/{user_id}` and the Restaurant Service write endpoints have no authentication yet. Service-to-service authentication is a future improvement.
- Kubernetes NetworkPolicy manifests are configured to restrict database access to the corresponding application services. However, the current Kind cluster uses the `kindnet` CNI, which does not enforce NetworkPolicies. Therefore, effective network isolation is not currently provided by these policies in this cluster.
- Kubernetes RBAC is configured to restrict developer access, and the developer ServiceAccount cannot retrieve Kubernetes Secrets.

## 8. Running It

- Docker Compose: `cp .env.example .env`, then `docker compose up --build -d`,
  then `./scripts/smoke-test.sh`.
- Kubernetes: see `k8s/app/README.md`.
- Unit tests: `pytest -q` inside each service folder.
