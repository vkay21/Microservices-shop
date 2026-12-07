# Deployment and CI/CD Guide

## 1. Overview

This guide describes the CI/CD pipeline implemented for the Microservices Shop project.

GitHub Actions automates testing, Docker image building, and publishing container images to GitHub Container Registry (GHCR).

The CI/CD implementation covers three microservices:

- User Service
- Restaurant Service
- Order Service

### Technologies

- GitHub Actions
- Python 3.12
- Pytest
- Docker and Docker Buildx
- GitHub Container Registry (GHCR)

## 2. GitHub Actions Workflows

Two GitHub Actions workflow files are maintained in the repository.

### 2.1 User Service CI

Workflow file:

`.github/workflows/user-service-ci.yml`

The workflow contains two jobs:

1. **Test:** Installs dependencies and runs automated tests.
2. **Docker Build:** Builds the Docker image and publishes it to GHCR when code is pushed to main.

### 2.2 Restaurant and Order Services CI

Workflow file:

`.github/workflows/other-services-ci.yml`

The workflow uses a matrix strategy to test and build both Restaurant and Order services.

It contains:

1. **Test:** Runs automated tests for Restaurant and Order services.
2. **Docker Build:** Builds Docker images for both services after successful tests.

### 2.3 Workflow Triggers

The workflows run on configured branch pushes and pull requests targeting main.

The User Service workflow also includes its configured Workstream 2 branches.

Feature branches and pull requests build images without publishing them.

## 3. Automated Testing

The CI workflows perform automated testing before Docker image publishing.

The testing process includes:

1. Checking out the repository.
2. Setting up Python 3.12.
3. Installing service dependencies.
4. Configuring CI-only environment variables where required.
5. Running automated tests using Pytest.

The Docker build job depends on successful completion of the test job.

This prevents images from being published when the corresponding tests fail.

## 4. Docker Image Build

The workflows use Docker Buildx and `docker/build-push-action` to build container images.

The image build contexts are:

- User Service: `services/user-service`
- Restaurant Service: `services/restaurant-service`
- Order Service: `services/order-service`

Each service uses its own Dockerfile.

Feature branches and pull requests build images without publishing them.

## 5. Publishing to GHCR

The workflows authenticate using GitHub's built-in `GITHUB_TOKEN`.

Required permissions include:

- `contents: read`
- `packages: write`

Publishing is enabled only for pushes to main.

### Published Images

The following container images are published to GitHub Container Registry:

| Microservice | GHCR Image |
|---|---|
| User Service | `ghcr.io/vkay21/microservices-shop` |
| Restaurant Service | `ghcr.io/vkay21/microservices-shop-restaurant-service` |
| Order Service | `ghcr.io/vkay21/microservices-shop-order-service` |

Image tags include:

- `latest`: Latest image from the default branch.
- `sha-<commit>`: Image identified by its Git commit.

## 6. Pulling Published Images

The published images can be pulled using Docker:

### User Service

```bash
docker pull ghcr.io/vkay21/microservices-shop:latest
