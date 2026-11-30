# Deployment and CI/CD Guide

## 1. Overview

This guide describes the CI/CD pipeline implemented for the User Service.

GitHub Actions automates testing, Docker image building, and publishing to GitHub Container Registry (GHCR).

### Technologies
- GitHub Actions
- Python 3.12
- Pytest
- Docker and Docker Buildx
- GitHub Container Registry

## 2. GitHub Actions Workflow

Workflow file: `.github/workflows/user-service-ci.yml`

The workflow contains two jobs:

1. **test:** Installs dependencies and runs automated tests.
2. **docker-build:** Builds the Docker image and publishes it to GHCR when code is pushed to main.

### Workflow Triggers

The workflow runs on pushes to:
- main
- workstream2-devops-quality
- workstream2-b2-docker-ci
- workstream2-b2-ghcr-publishing

It also runs when a pull request targets main.

## 3. Automated Testing

The test job:
1. Checks out the repository.
2. Sets up Python 3.12.
3. Installs dependencies from `services/user-service/requirements-dev.txt`.
4. Sets a CI-only JWT secret.
5. Runs `pytest -v`.

The Docker build job depends on the successful completion of the test job using `needs: test`.

## 4. Docker Image Build

The workflow uses Docker Buildx and `docker/build-push-action`.

- Build context: `services/user-service`
- Dockerfile: `services/user-service/Dockerfile`
- Registry: GitHub Container Registry

Feature branches and pull requests build the image without publishing it.

## 5. Publishing to GHCR

The workflow authenticates using GitHub's built-in `GITHUB_TOKEN`.

Permissions:
- `contents: read`
- `packages: write`

Publishing is enabled only for pushes to main.

Image tags:
- `latest`: Latest image from the default branch.
- `sha-<commit>`: Image identified by its Git commit.

Published image:

`ghcr.io/vkay21/microservices-shop`

## 6. Pulling the Published Image

```bash
docker pull ghcr.io/vkay21/microservices-shop:latest
