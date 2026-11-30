
# Troubleshooting Guide

This document provides basic troubleshooting steps for the Microservices Shop DevOps project.

## 1. Docker Issues

### Check Running Containers

```bash
docker ps
```

### Check Container Logs

```bash
docker logs <container-name>
```

### Check Docker Images

```bash
docker images
```

If a container is unhealthy, inspect its logs and health status to identify the problem before making changes.

## 2. Kubernetes Issues

### Check the Current Kubernetes Context

```bash
kubectl config current-context
```

### Check Project Pods

```bash
kubectl get pods -n microservices-shop
```

### Describe a Pod

```bash
kubectl describe pod <pod-name> -n microservices-shop
```

### Check Pod Logs

```bash
kubectl logs <pod-name> -n microservices-shop
```

If a pod is not running, inspect its events and logs to identify the cause before changing the deployment.

## 3. Monitoring Issues

### Check Monitoring Pods

```bash
kubectl get pods -n monitoring
```

### Check Monitoring Services

```bash
kubectl get svc -n monitoring
```

### Access Prometheus

```bash
kubectl port-forward -n monitoring svc/prometheus-server 9090:80
```

Open http://localhost:9090 in your browser.

### Access Grafana

```bash
kubectl port-forward -n monitoring svc/grafana 3000:80
```

Open http://localhost:3000 in your browser.

Keep the port-forward terminal open while accessing the service.

## 4. Centralized Logging Issues

### Check Loki and Alloy Pods

```bash
kubectl get pods -n monitoring
```

### Check Loki Logs

```bash
kubectl logs loki-0 -n monitoring
```

### Check Alloy Logs

```bash
kubectl logs <alloy-pod-name> -n monitoring
```

### Search Logs in Grafana Explore

Use the following LogQL query:

```logql
{namespace="default"}
```

Use the correct namespace and pod labels when searching for logs.

## 5. CI/CD Issues

If a GitHub Actions workflow fails:

1. Open the repository on GitHub.
2. Navigate to the Actions tab.
3. Open the failed workflow run.
4. Identify the failed job.
5. Review the job logs.
6. Fix the underlying issue and rerun the workflow.

Check automated tests before investigating Docker build or publishing failures.

## 6. General Troubleshooting Practices

- Inspect logs before restarting services.
- Check pod and container health.
- Verify Kubernetes namespaces and contexts.
- Review GitHub Actions logs when CI/CD fails.
- Avoid deleting project resources without confirming their purpose.
- Do not commit passwords, tokens, or other secrets to GitHub.

## 7. Conclusion

This guide provides basic troubleshooting commands and practices for Docker, Kubernetes, monitoring, centralized logging, and CI/CD.

These steps help developers identify problems and investigate them before making changes to the project environment.
