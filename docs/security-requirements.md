# Security Requirements

## 1. Purpose

The purpose of this document is to identify and implement security requirements for the Microservices Shop application.

The security approach follows the principle of least privilege to protect application services, infrastructure, credentials, and network communication.

## 2. Security Requirements

### 2.1 Role-Based Access Control (RBAC)

Use Kubernetes RBAC to control access to cluster resources based on user and service permissions.

### 2.2 Network Policies

Restrict network communication between application services and databases to only the connections required by the application.

Network Policy enforcement requires a compatible Kubernetes networking plugin (CNI).

### 2.3 Secrets Management

Store sensitive information such as database passwords and JWT secrets securely using Kubernetes Secrets.

Do not commit sensitive credentials to GitHub.

### 2.4 Container Security

Run application containers as non-root users where supported and use trusted container images.

### 2.5 API Security

Protect application endpoints using authentication and authorization.

### 2.6 Least Privilege

Grant users, services, and workloads only the permissions necessary to perform their responsibilities.

## 3. Implementation Status

The following security controls have been configured and validated:

### 3.1 RBAC

- Created a namespace-scoped Role named `developer-read-only`.
- Configured a RoleBinding for `developer-sa`.
- Verified that the developer ServiceAccount can list Pods and Deployments.
- Verified that it cannot delete Pods or create Deployments.
- Verified that it cannot retrieve Kubernetes Secrets.

### 3.2 Service Account Security

- Created a dedicated ServiceAccount named `user-service-sa`.
- Assigned it to the User Service Deployment.
- Disabled automatic ServiceAccount token mounting.

### 3.3 Secrets Management

- Created a Kubernetes Secret named `app-secrets`.
- Verified that application services and database deployments reference the required Secret keys.
- Avoided displaying or exposing secret values during verification.

### 3.4 Network Policies

- Created database-specific Network Policies for User, Restaurant, and Order databases.
- Configured pod selectors and database ports to define the intended access relationships.
- Validated the manifests and Kubernetes API resources.

**Important limitation:** The current Docker Desktop Kubernetes cluster uses `kindnet`. Actual Kubernetes Network Policy enforcement has not been verified with this CNI. Therefore, the configured policies should not be treated as a confirmed network isolation boundary.

### 3.5 Container and API Security

The project implements container security controls and internal service authentication between the Order Service and User Service.

The Order Service authenticates requests to the User Service using a shared internal service token. The token is stored in the Kubernetes Secret `app-secrets` and injected into both services through environment variables. The Order Service sends the token using the `X-Internal-Service-Token` HTTP header, and the User Service validates it using constant-time comparison with `hmac.compare_digest`.

Live Kubernetes verification confirmed:

- Requests without an internal token are rejected with HTTP 401.
- Requests with an invalid token are rejected with HTTP 401.
- Requests from the Order Service using the valid token are accepted successfully.

### Container Security Validation

Reviewed the User Service Deployment configuration and verified the security settings on the running Kubernetes Pod.

| Security Control | Verified Configuration |
|---|---|
| Non-root execution | `runAsNonRoot: true` |
| User ID | `runAsUser: 10001` |
| Privilege escalation | Disabled |
| Linux capabilities | All capabilities dropped |
| ServiceAccount token mounting | Disabled |
| Pod status | Running |
| Container readiness | 1/1 |
| Container restarts | 0 |

The live Pod verification confirmed that the configured container security controls are applied successfully.

## 4. Remaining Work

- Verify Network Policy enforcement using a compatible CNI, if resources permit.
- Perform final security validation and capture evidence.
- Include security implementation results and limitations in the final presentation.

## 5. Conclusion

The project implements several security controls, including Kubernetes RBAC, dedicated ServiceAccounts, Kubernetes Secrets, container security configurations, internal service authentication, and database-specific Network Policy configurations.

The RBAC permissions, Secret references, container security settings, and internal service authentication have been validated. However, Network Policy enforcement requires a compatible CNI before the configured network restrictions can be relied upon as an actual security boundary.

These controls and documented limitations demonstrate the project's approach to Kubernetes security and least-privilege access.
