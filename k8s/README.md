# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the Multi-Tenant SaaS platform to a Kubernetes cluster.

## Prerequisites

- Kubernetes cluster (v1.24+)
- kubectl configured
- Nginx Ingress Controller installed
- cert-manager for TLS certificates (optional but recommended)
- Docker image built and pushed to registry

## Quick Start

### 1. Update Configuration

Edit the following files with your specific values:

**secrets.yaml**: Replace all placeholder values with your actual secrets
**configmap.yaml**: Update domain names and environment-specific settings
**ingress.yaml**: Replace `yourdomain.com` with your actual domain

### 2. Build and Push Docker Image

```bash
# Build the image
docker build -t your-registry/multitenant-app:latest .

# Push to your registry
docker push your-registry/multitenant-app:latest

# Update deployment.yaml to use your image
```

### 3. Deploy to Kubernetes

```bash
# Apply all manifests in order
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secrets.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
```

Or apply all at once:

```bash
kubectl apply -f k8s/
```

### 4. Run Migrations

```bash
# Get Django pod name
kubectl get pods -n multitenant-saas

# Run migrations
kubectl exec -it <django-pod-name> -n multitenant-saas -- python manage.py migrate

# Create superuser
kubectl exec -it <django-pod-name> -n multitenant-saas -- python manage.py createsuperuser

# Collect static files (if needed)
kubectl exec -it <django-pod-name> -n multitenant-saas -- python manage.py collectstatic --noinput
```

### 5. Verify Deployment

```bash
# Check all pods are running
kubectl get pods -n multitenant-saas

# Check services
kubectl get svc -n multitenant-saas

# Check ingress
kubectl get ingress -n multitenant-saas

# View logs
kubectl logs -f deployment/django-backend -n multitenant-saas
```

## Architecture

```
┌─────────────────────────────────────────┐
│           Ingress (HTTPS/TLS)           │
│    yourdomain.com, *.yourdomain.com     │
└──────────────────┬──────────────────────┘
                   │
                   ▼
         ┌─────────────────┐
         │ Django Service  │
         │   (ClusterIP)   │
         └────────┬────────┘
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│  Django  │ │  Django  │ │  Django  │
│   Pod 1  │ │   Pod 2  │ │   Pod 3  │
└──────────┘ └──────────┘ └──────────┘
      │           │           │
      └───────────┼───────────┘
                  │
      ┌───────────┼───────────┐
      ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│PostgreSQL│ │  Redis   │ │  Celery  │
│ Service  │ │ Service  │ │  Workers │
└──────────┘ └──────────┘ └──────────┘
```

## Manifests Overview

| File | Purpose |
|------|---------|
| `namespace.yaml` | Creates isolated namespace |
| `configmap.yaml` | Non-sensitive environment variables |
| `secrets.yaml` | Sensitive credentials and API keys |
| `pvc.yaml` | Persistent storage for PostgreSQL |
| `deployment.yaml` | Django, Celery, PostgreSQL, Redis deployments |
| `service.yaml` | Internal service networking |
| `ingress.yaml` | External HTTPS access with TLS |

## Scaling

### Scale Django Backend

```bash
kubectl scale deployment django-backend --replicas=5 -n multitenant-saas
```

### Scale Celery Workers

```bash
kubectl scale deployment celery-worker --replicas=3 -n multitenant-saas
```

### Horizontal Pod Autoscaling (HPA)

```bash
# Auto-scale based on CPU
kubectl autoscale deployment django-backend \
  --cpu-percent=70 \
  --min=3 \
  --max=10 \
  -n multitenant-saas
```

## Monitoring

### Check Health

```bash
# Health check
kubectl exec -it <django-pod> -n multitenant-saas -- curl http://localhost:8000/health/

# Readiness check
kubectl exec -it <django-pod> -n multitenant-saas -- curl http://localhost:8000/health/ready/

# Prometheus metrics
kubectl exec -it <django-pod> -n multitenant-saas -- curl http://localhost:8000/metrics/
```

### View Logs

```bash
# Django logs
kubectl logs -f deployment/django-backend -n multitenant-saas

# Celery worker logs
kubectl logs -f deployment/celery-worker -n multitenant-saas

# Celery beat logs
kubectl logs -f deployment/celery-beat -n multitenant-saas

# All logs
kubectl logs -f -l app=django -n multitenant-saas
```

## Troubleshooting

### Pod Not Starting

```bash
# Describe pod to see events
kubectl describe pod <pod-name> -n multitenant-saas

# Check logs
kubectl logs <pod-name> -n multitenant-saas
```

### Database Connection Issues

```bash
# Test PostgreSQL connection
kubectl exec -it <django-pod> -n multitenant-saas -- \
  python manage.py dbshell
```

### Redis Connection Issues

```bash
# Test Redis connection
kubectl exec -it <redis-pod> -n multitenant-saas -- redis-cli ping
```

## Production Considerations

### Security

- [ ] Use encrypted secrets (e.g., Sealed Secrets, External Secrets Operator)
- [ ] Enable Pod Security Standards
- [ ] Configure Network Policies
- [ ] Use least-privilege service accounts
- [ ] Enable audit logging

### High Availability

- [ ] Run multiple replicas (already configured)
- [ ] Use Pod Disruption Budgets
- [ ] Configure anti-affinity rules
- [ ] Use managed database service (e.g., RDS, Cloud SQL)
- [ ] Use managed Redis (e.g., ElastiCache, Cloud Memorystore)

### Backup & Disaster Recovery

- [ ] Automate PostgreSQL backups
- [ ] Store backups in S3-compatible storage
- [ ] Test restore procedures regularly
- [ ] Document recovery time objectives (RTO)

### Monitoring & Observability

- [ ] Deploy Prometheus & Grafana
- [ ] Configure alerting rules
- [ ] Set up log aggregation (e.g., ELK, Loki)
- [ ] Implement distributed tracing

## Cleanup

```bash
# Delete all resources
kubectl delete namespace multitenant-saas
```

## Support

For issues or questions, refer to the main [README.md](../README.md) or create an issue.
