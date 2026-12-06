
# Kubernetes Network Policy Implementation

## 1. Overview

Implemented Kubernetes Network Policies in the `microservices-shop` namespace using Docker Desktop Kubernetes.

The objective is to control incoming network traffic, restrict unnecessary communication, and demonstrate the principle of least privilege.

The implementation includes:
- Test policies for demonstrating ingress restrictions.
- Database access policies for the three microservices.
- Kubernetes manifest validation and Kustomize integration.

## 2. Test Environment

Created three temporary pods:

- `test-server`: Nginx server receiving HTTP requests.
- `test-client`: Authorized client.
- `test-untrusted`: Unauthorized client.

Created a Kubernetes Service named `test-server` to provide a stable endpoint for accessing the Nginx pod.

The application environment contains:

- User Service and User DB.
- Restaurant Service and Restaurant DB.
- Order Service and Order DB.

## 3. Test Network Policies

### Deny Ingress Policy

File: `test-server-deny-ingress.yaml`

- Selects pods labelled `app=test-server`.
- Applies ingress restrictions.
- Denies incoming traffic by default.

### Allow Client Policy

File: `test-server-allow-client.yaml`

- Selects pods labelled `app=test-server`.
- Allows incoming traffic from pods labelled `run=test-client`.
- Permits TCP port 80 only.

Both policies apply within the `microservices-shop` namespace.

## 4. Database Network Policies

Created three database-specific Network Policies in:

`k8s/app/database-network-policies.yaml`

### User Database

Policy: `user-db-allow-user-service`

- Selects pods labelled `app=user-db`.
- Allows ingress from pods labelled `app=user-service`.
- Permits TCP port 5432.

### Restaurant Database

Policy: `restaurant-db-allow-restaurant-service`

- Selects pods labelled `app=restaurant-db`.
- Allows ingress from pods labelled `app=restaurant-service`.
- Permits TCP port 27017.

### Order Database

Policy: `order-db-allow-order-service`

- Selects pods labelled `app=order-db`.
- Allows ingress from pods labelled `app=order-service`.
- Permits TCP port 5432.

These policies specify the intended database access relationships using pod selectors and port restrictions.

## 5. Validation and Testing

### YAML and Kubernetes Validation

The original test policy manifests passed Kubernetes server-side dry-run validation.

The three database Network Policies also passed:

- `kubectl apply --dry-run=server -f k8s/app/database-network-policies.yaml`
- `kubectl apply --dry-run=server -k k8s/app`

Kustomize rendering was also successful.

The database policies were successfully created in the Kubernetes API.

### Earlier Test Connectivity Results

The following results were recorded during the earlier temporary-pod tests:

| Test | Expected Result | Recorded Result |
|---|---|---|
| Client before policy | HTTP 200 | HTTP 200 |
| Client after deny-ingress policy | Blocked | HTTP 000, timeout |
| Authorized client after allow policy | HTTP 200 | HTTP 200 |
| Unauthorized client | Blocked | HTTP 000, timeout |

### Current Network Plugin Limitation

Further investigation identified that the current Docker Desktop Kind cluster uses `kindnet`.

The cluster does not have a Network Policy enforcement engine such as Calico or Cilium installed.

Therefore:

- Kubernetes accepts and stores the Network Policy resources.
- The policies describe the intended access restrictions.
- Actual enforcement of these policies is not currently verified.
- The earlier connectivity test results should not be treated as proof of enforcement by the current networking plugin.

A separate test cluster with a Network Policy-capable CNI would be required to verify enforcement reliably.

## 6. Prometheus Integration

Added Prometheus annotations to the User, Restaurant, and Order Service Kubernetes Service manifests.

The annotations configure:

- `prometheus.io/scrape: "true"`
- `prometheus.io/path: "/metrics"`
- `prometheus.io/port: "8000"`

Kustomize rendering confirmed that all three Services include these annotations.

## 7. Security Benefits and Design

The database policies define the intended least-privilege communication model:

- User Service communicates with User DB.
- Restaurant Service communicates with Restaurant DB.
- Order Service communicates with Order DB.

This design limits the intended database access relationships to the corresponding application services.

Network Policy enforcement must be enabled by a compatible CNI before these restrictions can be relied upon as an actual security boundary.

## 8. Remaining Work

- Verify Network Policy enforcement using a separate cluster with a compatible CNI, if resources permit.
- Validate allowed and denied database connectivity under actual policy enforcement.
- Document any additional service-to-service communication requirements.
- Include the CNI enforcement limitation in the final project presentation.
