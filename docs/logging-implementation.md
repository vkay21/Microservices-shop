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

The following queries can be used in Grafana Explore.

### View logs from a specific pod

```logql
{pod="log-test-3"}
```

### View logs from a namespace

```logql
{namespace="default"}
```

### View logs from a specific container

```logql
{container="log-test-3"}
```

### Search for a specific log message

```logql
{pod="log-test-3"} |= "CENTRALIZED_LOG_TEST"
```

## 7. Testing and Validation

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

The Loki API was used to verify that the pod label was available and that all ten messages could be retrieved.

The following LogQL query was executed successfully in Grafana Explore:

```logql
{pod="log-test-3"}
```

**Validation result:** Grafana displayed all ten test log messages successfully.

## 8. Security and Limitations

- Alloy uses Kubernetes RBAC permissions to discover pods and access their logs.
- The configured RBAC permissions are limited to the required Kubernetes resources and read-only operations.
- Loki authentication is disabled for this local development setup.
- Loki uses local filesystem storage.
- Persistent storage is disabled, so stored logs may not survive pod replacement or environment recreation.
- Loki should not be exposed publicly without appropriate authentication and network security controls.

These settings are intended for a local development and demonstration environment, not production deployment.

## 9. Conclusion

Centralized logging was successfully implemented using Grafana Alloy, Grafana Loki, and Grafana.

Kubernetes container logs are collected, forwarded to Loki, and searchable through Grafana Explore. Kubernetes metadata labels allow logs to be filtered by pod, namespace, container, and node.

The successful retrieval of all ten test messages confirms that the centralized logging pipeline is functioning correctly.
