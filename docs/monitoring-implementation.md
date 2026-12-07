# Prometheus and Grafana Monitoring Implementation

## 1. Overview

This document describes the monitoring setup implemented for the Microservices Shop project using Prometheus and Grafana.

Prometheus collects monitoring metrics from the Kubernetes cluster, while Grafana provides dashboards to visualize those metrics.

The monitoring setup helps us observe cluster health, resource usage, monitored targets, and pod status.

## 2. Tools Used

- **Prometheus:** Collects and stores monitoring metrics.
- **Grafana:** Visualizes metrics through dashboards.
- **Kubernetes:** Runs the monitoring components.
- **Helm:** Installs and manages Prometheus and Grafana.

## 3. Deployment Configuration

Prometheus and Grafana were installed using Helm in the `monitoring` namespace of the Docker Desktop Kubernetes cluster.

The following configuration files are maintained in the repository:

- `prometheus-values.yaml`
- `grafana-community-values.yaml`

Resource limits were configured to reduce excessive resource consumption in the local environment.

Persistent storage was disabled for both Prometheus and Grafana because this setup is intended for a local demonstration environment.

**Note:** Monitoring data and dashboard configurations may be lost if the relevant pods or releases are removed.

## 4. Grafana Data Source

Prometheus was configured as the default Grafana data source.

The internal Kubernetes service URL is:

`http://prometheus-server.monitoring.svc.cluster.local`

Grafana connects to Prometheus through this service to retrieve monitoring metrics.

## 5. Monitoring Dashboard

A Grafana dashboard named **Microservices Shop - Monitoring Dashboard** was created to monitor Kubernetes infrastructure and application performance.

The dashboard contains 13 monitoring panels.

### 5.1 Infrastructure Monitoring

**Panel 1: Prometheus Target Health**

PromQL query:

`up`

Displays the health status of monitored Prometheus targets. A value of `1` indicates that a target is reachable.

**Panel 2: Total Monitored Targets**

PromQL query:

`count(up)`

Displays the total number of monitored targets.

**Panel 3: Kubernetes CPU Usage**

PromQL query:

`100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])))`

Shows the percentage of CPU currently being used across the monitored node CPUs.

**Panel 4: Kubernetes Memory Usage**

PromQL query:

`100 * (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))`

Shows the percentage of memory being used on the monitored node.

**Panel 5: Running Kubernetes Pods**

PromQL query:

`sum(kube_pod_status_phase{phase="Running"})`

Displays the number of running Kubernetes pods.

**Panel 6: Kubernetes Pod Status by Phase**

PromQL query:

`sum by (phase) (kube_pod_status_phase)`

Shows the number of pods in different Kubernetes phases, including Running, Pending, Failed, Succeeded, and Unknown.

### 5.2 Application Monitoring

The dashboard also includes the following application-level monitoring panels:

**Panel 7: Python Garbage Collection Rate by Service**

Monitors Python garbage collection activity for the application services.

**Panel 8: Microservices Application Health**

Displays the health status of the monitored microservices.

**Panel 9: Microservices Memory Usage**

Monitors memory consumption by the microservices.

**Panel 10: Microservices CPU Usage**

Monitors CPU resource usage by the microservices.

### 5.3 Application Performance Monitoring

Application metrics are collected from the User, Restaurant, and Order services through their `/metrics` endpoints.

**Panel 11: HTTP Requests per Second**

PromQL query:

`sum by (service) (rate(http_requests_total{namespace="microservices-shop"}[5m]))`

Displays the HTTP request rate for each microservice.

**Panel 12: Average HTTP Request Duration**

PromQL query:

`1000 * (sum by (service) (rate(http_request_duration_seconds_sum{namespace="microservices-shop"}[5m])) / sum by (service) (rate(http_request_duration_seconds_count{namespace="microservices-shop"}[5m])))`

Displays the average HTTP request duration in milliseconds for each microservice.

**Panel 13: HTTP Error Rate (%)**

PromQL query:

`(sum by (service) (rate(http_requests_total{namespace="microservices-shop",status=~"4xx|5xx"}[5m])) or (0 * sum by (service) (rate(http_requests_total{namespace="microservices-shop"}[5m])))) / sum by (service) (rate(http_requests_total{namespace="microservices-shop"}[5m])) * 100`

Displays the percentage of HTTP 4xx and 5xx responses for each microservice.

The error rate depends on the selected observation window and available request traffic.

## 6. Accessing Grafana

Grafana can be accessed locally using Kubernetes port forwarding.

Run:

`kubectl port-forward -n monitoring svc/grafana 3000:80`

Then open:

`http://localhost:3000`

The Grafana admin credentials are stored in a Kubernetes Secret named `grafana-admin`. Credentials are not stored in the GitHub repository.

Keep the port-forward terminal running while accessing Grafana.

## 7. Monitoring Validation

The monitoring implementation was validated through Prometheus and Grafana.

The following checks were completed:

- Confirmed that Prometheus successfully scrapes the User, Restaurant, and Order services.
- Verified application metrics from all three `/metrics` endpoints.
- Confirmed that HTTP request rates can be queried by service.
- Verified average HTTP request duration using Prometheus histogram metrics.
- Verified HTTP error-rate calculations for all three services.
- Confirmed that Grafana dashboards display application and infrastructure metrics.
- Verified Kubernetes resource and pod monitoring.

## 8. Monitoring Limitations and Future Improvements

The current monitoring setup is designed for a local demonstration environment.

Potential future improvements include:

- Configure alerts for unhealthy services and high resource usage.
- Export and version-control Grafana dashboard configurations.
- Configure persistent storage for production environments.
- Improve dashboard coverage with additional application-specific metrics.
- Configure production-ready monitoring and alerting policies.

## 9. Conclusion

Prometheus and Grafana provide monitoring for both Kubernetes infrastructure and application performance in the Microservices Shop project.

The dashboard provides visibility into infrastructure health, CPU and memory usage, application health, HTTP request rates, average response duration, and HTTP error rates.

These monitoring capabilities help identify performance issues and observe the operational health of the three microservices.
