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

A Grafana dashboard named **Microservices Shop - Monitoring Dashboard** was created.

It contains six panels:

### Panel 1: Prometheus Target Health

**PromQL query:**

`up`

Displays the health status of monitored Prometheus targets. A value of `1` indicates that a target is reachable.

### Panel 2: Total Monitored Targets

**PromQL query:**

`count(up)`

Displays the total number of monitored targets.

### Panel 3: Kubernetes CPU Usage

**PromQL query:**

`100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[5m])))`

Shows the percentage of CPU currently being used across the monitored node CPUs.

### Panel 4: Kubernetes Memory Usage

**PromQL query:**

`100 * (1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes))`

Shows the percentage of memory being used on the monitored node.

### Panel 5: Running Kubernetes Pods

**PromQL query:**

`sum(kube_pod_status_phase{phase="Running"})`

Displays the number of running Kubernetes pods.

### Panel 6: Kubernetes Pod Status by Phase

**PromQL query:**

`sum by (phase) (kube_pod_status_phase)`

Shows the number of pods in different Kubernetes phases, including Running, Pending, Failed, Succeeded, and Unknown.

## 6. Accessing Grafana

Grafana can be accessed locally using Kubernetes port forwarding.

Run:

`kubectl port-forward -n monitoring svc/grafana 3000:80`

Then open:

`http://localhost:3000`

The Grafana admin credentials are stored in a Kubernetes Secret named `grafana-admin`. Credentials are not stored in the GitHub repository.

Keep the port-forward terminal running while accessing Grafana.

## 7. Monitoring Limitations

The current dashboard focuses on Kubernetes infrastructure monitoring.

The following application-level metrics are not yet implemented:

- HTTP request count.
- Application response time.
- Application error rate.
- Individual microservice availability.
- Application-specific performance metrics.

These can be added when the application services expose suitable metrics.

## 8. Future Improvements

- Add application-level metrics for User, Product, and Order services.
- Create alerts for unhealthy services and high resource usage.
- Export and version-control the Grafana dashboard configuration.
- Configure persistent storage for production environments.
- Integrate centralized logging using Loki and Grafana Alloy.

## 9. Conclusion

Prometheus and Grafana provide a foundation for monitoring the Kubernetes environment used by the Microservices Shop project.

The dashboard makes it easier to observe target health, CPU and memory usage, and Kubernetes pod status. Further improvements will extend monitoring to application performance and centralized logging.
