# Deploying the Food Delivery App to Kubernetes (Docker Desktop)

This guide describes deploying the application to Docker Desktop Kubernetes using the `microservices-shop` namespace.

Everything runs in the `microservices-shop` namespace, the same one used by the RBAC Role (`k8s/rbac`) and Network Policies (`k8s/network-policies`).

| File | What it creates |
|---|---|
| `namespace.yaml` | The `microservices-shop` namespace |
| `configmap.yaml` | `app-config`: service URLs and MongoDB database name |
| `secrets.example.yaml` | Example only. The actual `app-secrets` Secret is created from local `.env` |
| `user-db.yaml`, `order-db.yaml` | PostgreSQL Deployment, Service and persistent volume |
| `restaurant-db.yaml` | MongoDB Deployment, Service and persistent volume |
| `user-service.yaml`, `restaurant-service.yaml`, `order-service.yaml` | Application Deployments and ClusterIP Services |
| `web.yaml` | Web front end Deployment and Service (nginx, non-root) |
| `hpa.yaml` | Autoscalers configured for 1 to 4 replicas at 50% CPU |
| `kustomization.yaml` | Applies the Kubernetes resources together |

Run commands from the repository root using your normal user account.

## 1. Verify Docker Desktop Kubernetes

Start Docker Desktop and ensure Kubernetes is enabled.

Verify the active context:

```bash
kubectl config current-context
kubectl get nodes
```

The expected context is `docker-desktop`, and the Kubernetes node should be Ready.

## 2. Build the Docker images

Docker Desktop Kubernetes uses the Docker Desktop container environment.

Build the three application images:

```bash
docker build -t user-service:1.0 ./services/user-service
docker build -t restaurant-service:1.0 ./services/restaurant-service
docker build -t order-service:1.0 ./services/order-service
docker build -t web:1.0 ./services/web
```

Verify the images:

```bash
docker images | grep -E "user-service|restaurant-service|order-service"
```

The Deployments use these local `:1.0` tags so the manifests work on any
machine. The GHCR images are built for amd64 only and do not run on ARM.

**Minikube instead of Docker Desktop:** Minikube has its own image store, so
load the images after building them:

```bash
minikube image load user-service:1.0
minikube image load restaurant-service:1.0
minikube image load order-service:1.0
minikube image load web:1.0
```

After changing code, rebuild with the same tag, load again, and run
`kubectl rollout restart deployment/<name> -n microservices-shop`.

## 3. Create the namespace and Kubernetes Secret

The actual Secret is created from the local `.env` file. Do not commit `.env` or expose its values.

```bash
cp -n .env.example .env
```

Edit `.env` and configure the required database credentials, JWT secret and internal service token.

Create the namespace:

```bash
kubectl apply -f k8s/app/namespace.yaml
```

Create the Kubernetes Secret:

```bash
kubectl create secret generic app-secrets \
  --from-env-file=.env \
  -n microservices-shop
```

Verify that the Secret exists without displaying its values:

```bash
kubectl get secret app-secrets -n microservices-shop
```

If the Secret already exists, update it carefully using your local `.env` rather than creating a duplicate.

## 4. Deploy the application

Apply the Kubernetes manifests:

```bash
kubectl apply -k k8s/app
```

Check the application resources:

```bash
kubectl get deploy,pods,svc,hpa,pvc -n microservices-shop -o wide
```

Wait until the application Pods are ready:

```bash
kubectl get pods -n microservices-shop -w
```

Press Ctrl+C after checking the Pod status.

## 5. Verify Kubernetes service discovery

Kubernetes Services provide internal DNS names that allow application services to communicate.

Run:

```bash
kubectl run dns-test -n microservices-shop \
  --rm -it --image=busybox:1.36 --restart=Never -- sh -c \
  "nslookup order-service; wget -qO- http://user-service:8000/health; echo; wget -qO- http://restaurant-service:8000/health; echo; wget -qO- http://order-service:8000/health"
```

This checks service DNS resolution and application health endpoints.

## 6. Access services locally

Use separate terminals to create port-forwards:

```bash
kubectl port-forward -n microservices-shop svc/user-service 8001:8000
```

```bash
kubectl port-forward -n microservices-shop svc/restaurant-service 8002:8000
```

```bash
kubectl port-forward -n microservices-shop svc/order-service 8003:8000
```

The services can then be accessed locally through ports 8001, 8002 and 8003.

The project's smoke-test script can be used when the required local configuration and endpoints are available.

To use the web front end instead, forward its Service and open http://localhost:8080:

```bash
kubectl port-forward -n microservices-shop svc/web 8080:80
```

The `web` pod forwards `/api/*` to `user-service`, `restaurant-service` and
`order-service` through Kubernetes DNS, so only this one port-forward is needed.

## 7. Horizontal Pod Autoscaling

The application HPAs are configured with:

- Minimum replicas: 1
- Maximum replicas: 4
- Target CPU utilization: 50%

Inspect the autoscaler:

```bash
kubectl get hpa -n microservices-shop
kubectl describe hpa -n microservices-shop
```

Check resource metrics:

```bash
kubectl top pods -n microservices-shop
kubectl top nodes
```

The HPA configuration and metrics availability were verified. Successful scale-up under load has not been confirmed.

## 8. Rolling updates and rollback

Build a new image when application code changes:

```bash
docker build -t restaurant-service:1.1 ./services/restaurant-service
```

Update the Deployment:

```bash
kubectl set image deployment/restaurant-service \
  restaurant-service=restaurant-service:1.1 \
  -n microservices-shop
```

Check rollout status:

```bash
kubectl rollout status deployment/restaurant-service -n microservices-shop
```

Inspect rollout history:

```bash
kubectl rollout history deployment/restaurant-service -n microservices-shop
```

Rollback if necessary:

```bash
kubectl rollout undo deployment/restaurant-service -n microservices-shop
```

## Troubleshooting

| Symptom | Check / fix |
|---|---|
| `ErrImagePull` / `ImagePullBackOff` | Check that the image exists in Docker Desktop and the Deployment image name and pull policy are correct |
| `CreateContainerConfigError` | Check whether the Kubernetes Secret exists and contains the required keys |
| `CrashLoopBackOff` | Inspect logs using `kubectl logs` and check database connectivity |
| HPA shows `<unknown>` targets | Check metrics availability using `kubectl top pods` and inspect the metrics API |
| Pods remain Pending | Inspect `kubectl describe pod` and check available Docker Desktop resources |

## Cleanup

The microservices-shop namespace is shared by application, RBAC, and NetworkPolicy resources. Deleting the namespace removes all resources inside it, including resources created separately from this Kustomization. Only remove the namespace when you intend to delete the entire project environment. Otherwise, delete individual application resources selectively.
