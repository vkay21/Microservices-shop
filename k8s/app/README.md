# Deploying the Food Delivery App to Kubernetes (Minikube)

Everything runs in the `microservices-shop` namespace, the same one used by
the RBAC Role (`k8s/rbac`) and Network Policies (`k8s/network-policies`).

| File | What it creates |
|---|---|
| `namespace.yaml` | The `microservices-shop` namespace |
| `configmap.yaml` | `app-config`: service URLs (Kubernetes DNS names) and Mongo database name |
| `secrets.example.yaml` | Example only. The real `app-secrets` Secret is created from `.env` |
| `user-db.yaml`, `order-db.yaml` | PostgreSQL Deployment + Service + 1Gi volume each |
| `restaurant-db.yaml` | MongoDB Deployment + Service + 1Gi volume |
| `user-service.yaml`, `restaurant-service.yaml`, `order-service.yaml` | App Deployment (probes, limits, non-root, rolling updates) + ClusterIP Service |
| `hpa.yaml` | Autoscalers: 1 to 4 pods each at 50% CPU |
| `kustomization.yaml` | Applies all of the above with one command |

Run every command from the repo root as your normal user (not root).

## 1. Start Minikube and enable metrics

```bash
minikube start
minikube addons enable metrics-server
kubectl get nodes
```

## 2. Build the three images inside Minikube

Minikube has its own image store, so no registry is needed.

```bash
minikube image build -t user-service:1.0 services/user-service
minikube image build -t restaurant-service:1.0 services/restaurant-service
minikube image build -t order-service:1.0 services/order-service
minikube image ls | grep -E "user-service|restaurant-service|order-service"
```

## 3. Create the namespace and the Secret

The Secret comes from your local `.env` (copy `.env.example` first if you
have not). Nothing secret is stored in Git.

```bash
cp -n .env.example .env        # then edit the passwords in .env
kubectl apply -f k8s/app/namespace.yaml
kubectl create secret generic app-secrets --from-env-file=.env -n microservices-shop
kubectl get secret app-secrets -n microservices-shop
```

## 4. Deploy everything

```bash
kubectl apply -k k8s/app
kubectl get pods -n microservices-shop -w      # Ctrl+C when all are 1/1 Running
```

The services may restart once or twice while their databases start; that is
normal. Then check everything:

```bash
date
kubectl get deploy,pods,svc,hpa,pvc -n microservices-shop -o wide
```

## 5. Check service discovery (Kubernetes DNS)

From a temporary pod, call each service by name, the same way the Order
Service does:

```bash
kubectl run dns-test -n microservices-shop --rm -it --image=busybox:1.36 --restart=Never -- sh -c \
 "nslookup order-service; wget -qO- http://user-service:8000/health; echo; wget -qO- http://restaurant-service:8000/health; echo; wget -qO- http://order-service:8000/health"
```

## 6. Run the end-to-end order flow in the cluster

Open three port-forwards in a second terminal:

```bash
kubectl port-forward -n microservices-shop svc/user-service 8001:8000 &
kubectl port-forward -n microservices-shop svc/restaurant-service 8002:8000 &
kubectl port-forward -n microservices-shop svc/order-service 8003:8000 &
```

Back in the first terminal:

```bash
./scripts/smoke-test.sh
```

Stop the port-forwards afterwards with `kill %1 %2 %3` (in the second terminal).

## 7. Autoscaling (HPA) test

Watch the autoscaler in one terminal:

```bash
kubectl get hpa -n microservices-shop -w
```

In another terminal, generate load on the Restaurant Service:

```bash
kubectl run load -n microservices-shop --rm -it --image=busybox:1.36 --restart=Never -- sh -c \
 "for i in 1 2 3 4; do (while true; do wget -qO- http://restaurant-service:8000/restaurants >/dev/null; done) & done; wait"
```

Within 1-2 minutes the CPU target goes above 50% and REPLICAS rises from 1
toward 4. Check with `kubectl get pods -n microservices-shop -l app=restaurant-service`.
Stop the load with Ctrl+C. The HPA scales back down after about 5 minutes.

## 8. Rolling update demo

```bash
minikube image build -t restaurant-service:1.1 services/restaurant-service
kubectl set image deployment/restaurant-service restaurant-service=restaurant-service:1.1 -n microservices-shop
kubectl rollout status deployment/restaurant-service -n microservices-shop
kubectl rollout history deployment/restaurant-service -n microservices-shop
kubectl rollout undo deployment/restaurant-service -n microservices-shop   # roll back
```

`maxUnavailable: 0` means an old pod is only removed after a new pod passes
its readiness probe, so the service stays up during the update.

## Troubleshooting

| Symptom | Check / fix |
|---|---|
| `ErrImagePull` / `ImagePullBackOff` on an app pod | Image not built in Minikube: repeat step 2, check `minikube image ls` |
| `CreateContainerConfigError` | Secret missing or key misspelled: `kubectl describe pod <pod> -n microservices-shop` |
| App pod `CrashLoopBackOff` | `kubectl logs <pod> -n microservices-shop`; usually the database is still starting |
| HPA shows `<unknown>` targets | `minikube addons enable metrics-server`, then wait a minute |
| Pods `Pending` | Not enough memory: `kubectl describe pod`; give Minikube more RAM or stop other workloads |

To remove everything: `kubectl delete -k k8s/app` (the volumes go too) and
`kubectl delete secret app-secrets -n microservices-shop`.
