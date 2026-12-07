
# Kubernetes RBAC Implementation

## 1. Overview

Implemented Kubernetes Role-Based Access Control (RBAC) for the Microservices Shop project using Docker Desktop Kubernetes.

The goal is to apply the principle of least privilege by restricting access to Kubernetes resources and assigning dedicated identities to application workloads.

## 2. Namespace

Created a dedicated namespace:

- `microservices-shop`

This separates project resources from the default namespace.

## 3. Service Accounts

The namespace contains the following Service Accounts:

- `user-service-sa`: Dedicated identity for the User Service. Automatic ServiceAccount token mounting is disabled.
- `developer-sa`: Test identity used to validate developer read-only permissions.
- `default`: Kubernetes-provided namespace ServiceAccount.

The User Service Deployment explicitly uses `user-service-sa`.

## 4. Role Configuration

Created a namespace-scoped Role named `developer-read-only`.

Allowed resources:
- Pods
- Services
- Deployments
- ReplicaSets

Allowed operations:
- `get`
- `list`
- `watch`

The Role does not grant permission to create, update, patch, or delete these resources.

## 5. RoleBinding

Created `developer-read-only-binding` to connect the `developer-sa` ServiceAccount to the `developer-read-only` Role.

The binding applies only within the `microservices-shop` namespace.

## 6. User Service Integration

Integrated the dedicated ServiceAccount into the User Service Deployment.

Configuration:
- ServiceAccount: `user-service-sa`
- `automountServiceAccountToken: false`

This prevents the User Service Pod from automatically receiving a Kubernetes API access token.

The configuration is maintained in:
- `k8s/app/user-service-sa.yaml`
- `k8s/app/user-service.yaml`
- `k8s/app/kustomization.yaml`

## 7. Validation and Testing

Validated the YAML configurations using Kubernetes server-side dry-run.

Applied the Role and RoleBinding successfully.

Permission tests using `kubectl auth can-i` produced these results:

| Test | Expected | Actual |
|---|---|---|
| List Pods | Yes | Yes |
| List Deployments | Yes | Yes |
| Delete Pods | No | No |
| Create Deployments | No | No |

### Secret Access Verification

Validated access to Kubernetes Secrets using `kubectl auth can-i`.

| Test | Expected | Actual |
|---|---|---|
| Retrieve Secrets using `developer-sa` | No | No |

The developer ServiceAccount cannot retrieve Kubernetes Secrets, helping protect sensitive application configuration and credentials from unauthorized access.

### User Service Verification

After integrating the dedicated ServiceAccount:

| Test | Result |
|---|---|
| ServiceAccount assigned | `user-service-sa` |
| Automatic token mounting | Disabled |
| Pod status | Running |
| Container readiness | 1/1 |
| Container restarts | 0 |
| Database initialization | Successful |
| Health endpoint | HTTP 200 |

The User Service rolling update completed successfully.

### Latest Permission Verification

Performed an additional permission check using the `developer-sa` ServiceAccount.

| Test | Actual Result |
|---|---|
| Get Pods | Yes |
| Get Secrets | No |

The results confirm that the developer ServiceAccount has read access to permitted Kubernetes resources but does not have permission to retrieve sensitive Kubernetes Secrets.

This validates the least-privilege RBAC configuration.

## 8. Security Benefits

- Applies least-privilege access.
- Limits developer permissions to read-only operations.
- Prevents the developer ServiceAccount from retrieving Kubernetes Secrets.
- Uses namespace-scoped access rather than granting cluster-wide permissions.
- Assigns a dedicated ServiceAccount to the User Service.
- Disables unnecessary automatic API token mounting.
