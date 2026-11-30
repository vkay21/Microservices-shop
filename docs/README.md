# Project Documentation

This folder contains the technical documentation for the
Microservices Shop DevOps project.

## Documentation Index

### 1. Architecture
File: architecture.md

Contains:
- Microservices architecture overview
- Individual service responsibilities
- REST API endpoints and contracts
- Service-to-service communication
- Database design
- Architecture diagrams

### 2. Testing Strategy
File: testing-strategy.md

Contains:
- Unit testing approach
- Integration testing
- End-to-end testing
- Automated test cases
- Test execution results

### 3. Deployment and CI/CD
File: deployment-guide.md

Contains:
- GitHub Actions CI/CD workflow
- Automated testing
- Docker image building
- GitHub Container Registry publishing
- Deployment instructions

### 4. Security Requirements
File: security-requirements.md

Contains:
- Kubernetes RBAC
- Network Policies
- Secrets Management
- Container Security
- API Security
- Least Privilege

### 5. RBAC Implementation
File: rbac-implementation.md

Contains:
- Kubernetes Service Accounts
- Developer read-only Role
- RoleBinding configuration
- Permission validation

### 6. Network Policy Implementation
File: network-policy-implementation.md

Contains:
- Default-deny ingress policy
- Authorized client access
- Network isolation
- Connectivity testing

### 7. Monitoring Implementation
File: monitoring-implementation.md

Contains:
- Prometheus metrics collection
- Grafana dashboards
- Kubernetes resource monitoring
- Monitoring configuration and validation

### 8. Centralized Logging Implementation
File: logging-implementation.md

Contains:
- Grafana Loki
- Grafana Alloy
- Kubernetes container log collection
- LogQL queries
- Logging validation

### 9. Original Monitoring and Logging Plan
File: monitoring-logging-plan.md

Contains the original monitoring and logging plan for reference.

## Documentation Maintenance

Documentation will be updated throughout the project
as services, infrastructure, testing, and deployment
configurations are implemented and integrated.
