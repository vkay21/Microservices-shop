# Centralized Logging Implementation

## 1. Overview

This implementation provides centralized logging for the Kubernetes environment using Grafana Loki and Grafana Alloy.

The objective is to collect logs from Kubernetes pods, forward them to a centralized logging system, and make them searchable through Grafana.

## 2. Architecture

The centralized logging pipeline consists of three main components:

- **Grafana Alloy:** Discovers Kubernetes pods, collects container logs, and forwards them to Loki.
- **Grafana Loki:** Receives, stores, and indexes log streams.
- **Grafana:** Provides a graphical interface to search, explore, and analyze logs.

### Logging Flow

1. Alloy discovers Kubernetes pods using Kubernetes service discovery.
2. Alloy collects container logs from the discovered pods.
3. Kubernetes metadata is mapped to Loki labels.
4. Alloy forwards the logs to Loki.
5. Grafana connects to Loki as a data source.
6. Users search and explore logs using LogQL queries.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Kubernetes | Container orchestration |
| Grafana Alloy | Log collection and forwarding |
| Grafana Loki | Centralized log storage and querying |
| Grafana | Log visualization and exploration |
| Helm | Installation and configuration management |

## 4. Installation and Configuration

Loki and Alloy were installed in the `monitoring` Kubernetes namespace using Helm.

### Loki Configuration

The Loki configuration is maintained in `loki-values.yaml`.

Key configuration settings:

- Deployment mode: Monolithic
- Authentication: Disabled for the local development environment
- Storage: Local filesystem
- Replicas: One
- Persistent storage: Disabled

Loki is configured to receive log data from Grafana Alloy.

### Alloy Configuration

The Alloy configuration is maintained in `alloy-values.yaml`.

The configuration uses Kubernetes service discovery to identify pods and collect their container logs.

The `discovery.relabel` component maps Kubernetes metadata into Loki labels:

| Kubernetes Metadata | Loki Label |
|---|---|
| Pod name | `pod` |
| Namespace | `namespace` |
| Container name | `container` |
| Node name | `node` |

The `loki.source.kubernetes` component collects the logs, and `loki.write` forwards them to the Loki endpoint:

`http://loki.monitoring.svc.cluster.local:3100/loki/api/v1/push`

## 5. Grafana Data Source

Grafana was configured with Loki as its data source.

The Loki service URL used in Grafana is:

`http://loki.monitoring.svc.cluster.local:3100`

The data source connection was tested successfully.

## 6. LogQL Queries

The following queries can be used in Grafana Explore to search and analyze centralized logs.

### View logs from the Microservices Shop namespace

```logql
{namespace="microservices-shop"}
```

Displays logs collected from pods in the Microservices Shop namespace.

### View application logs from all three microservices

```logql
{namespace="microservices-shop", pod=~".*(user-service|restaurant-service|order-service).*"}
```

Displays logs from the User, Restaurant, and Order services.

### Search for application errors

```logql
{namespace="microservices-shop", pod=~".*(user-service|restaurant-service|order-service).*"} |= "ERROR"
```

Searches application logs for messages containing ERROR.

### Search for application warnings

```logql
{namespace="microservices-shop", pod=~".*(user-service|restaurant-service|order-service).*"} |= "WARNING"
```

Searches application logs for messages containing WARNING.

## 7. Testing and Validation

The centralized logging pipeline was validated using Grafana Explore and Loki.

### 7.1 Test Pod Validation

A temporary Kubernetes test pod named `log-test-3` was created to generate sample log messages.

The pod generated ten messages:

- CENTRALIZED_LOG_TEST_1
- CENTRALIZED_LOG_TEST_2
- CENTRALIZED_LOG_TEST_3
- CENTRALIZED_LOG_TEST_4
- CENTRALIZED_LOG_TEST_5
- CENTRALIZED_LOG_TEST_6
- CENTRALIZED_LOG_TEST_7
- CENTRALIZED_LOG_TEST_8
- CENTRALIZED_LOG_TEST_9
- CENTRALIZED_LOG_TEST_10

The logs were successfully collected by Alloy and stored in Loki.

All ten test messages were retrieved successfully through Grafana Explore.

### 7.2 Application Log Validation

The logging pipeline was also tested with the actual application services.

The following checks were completed:

- Retrieved logs from the `microservices-shop` namespace.
- Verified application logs from User Service.
- Verified application logs from Restaurant Service.
- Verified application logs from Order Service.
- Confirmed that Kubernetes metadata such as pod and namespace labels is available.
- Observed application health-check requests with HTTP 200 responses.

### 7.3 Error and Warning Log Checks

The following queries were executed:

**ERROR logs:**

```logql
{namespace="microservices-shop", pod=~".*(user-service|restaurant-service|order-service).*"} |= "ERROR"
```

**WARNING logs:**

```logql
{namespace="microservices-shop", pod=~".*(user-service|restaurant-service|order-service).*"} |= "WARNING"
```

No matching ERROR or WARNING messages were returned during the selected one-hour observation window.

This result reflects the selected observation period and does not establish that errors or warnings never occurred.

**Validation result:** Logs from all three application services were successfully collected and searchable through Grafana Explore.

## 8. Security and Limitations

- Alloy uses Kubernetes RBAC permissions to discover pods and access their logs.
- Loki authentication is disabled for this local development setup.
- Loki uses local filesystem storage.
- Persistent storage is disabled, so stored logs may not survive pod replacement or environment recreation.
- Loki should not be exposed publicly without appropriate authentication and network security controls.
- Log availability depends on the running monitoring components and configured storage.

These settings are intended for a local development and demonstration environment, not production deployment.

## 9. Conclusion

Centralized logging was successfully implemented using Grafana Alloy, Grafana Loki, and Grafana.

Kubernetes container logs are collected by Alloy, forwarded to Loki, and searchable through Grafana Explore.

The logging pipeline was validated using both temporary test-pod messages and actual application logs from the User, Restaurant, and Order services.

Kubernetes metadata labels allow logs to be filtered by namespace, pod, and container.

This implementation provides centralized visibility into application activity and supports troubleshooting and operational monitoring.
