# Day 12 — Argo CD GitOps Implementation

## 1. Objective

Implement GitOps-based continuous delivery for ReelRadar using Argo CD and Helm, with separate development, staging, and production environments.

## 2. Architecture

- Kubernetes distribution: kind (local Kubernetes cluster)
- GitOps controller: Argo CD v3.6.7
- Deployment packaging: Helm
- Git repository: https://github.com/prashant281188/reelradar-devops
- Helm chart: `helm/reelradar`
- Argo CD namespace: `argocd`

### Environment mapping

| Environment | Kubernetes namespace | Helm values file | Sync policy |
|---|---|---|---|
| Development | dev | values-dev.yaml | Automated |
| Staging | staging | values-staging.yaml | Automated |
| Production | prod | values-prod.yaml | Manual |

All three Argo CD Applications track the `feat/day-12-argocd` branch.

## 3. GitOps workflow

1. Developer changes application or Helm configuration.
2. Changes are committed and pushed to Git.
3. Argo CD detects the new Git revision.
4. Argo CD renders the Helm chart using the environment-specific values file.
5. Development and staging automatically synchronize.
6. Production changes require an explicit manual synchronization.
7. Argo CD continuously monitors synchronization and health.

## 4. Environment configuration

| Setting | Development | Staging | Production |
|---|---|---|---|
| APP_ENV | dev | staging | prod |
| LOG_LEVEL | DEBUG | INFO | INFO |
| DEBUG | false | false | false |
| Backend replicas | 1 | 2 | 2 |
| Frontend replicas | 1 | 2 | 2 |

PostgreSQL runs with one replica in each environment.

## 5. Production release control

Production uses manual synchronization.

The production release was explicitly approved and deployed using:

```bash
argocd app sync reelradar-prod
argocd app wait reelradar-prod --sync --health --timeout 300
```

Verified production configuration:

- APP_ENV: prod
- LOG_LEVEL: INFO
- DEBUG: false
- Backend: 2/2 replicas
- Frontend: 2/2 replicas
- PostgreSQL: 1/1 replica

Argo CD reported the production Application as Synced and Healthy after deployment.

## 6. GitOps rollback demonstration

A controlled configuration change was performed in development.

### Initial state

`LOG_LEVEL=DEBUG`

### Temporary change

Changed development logging from DEBUG to WARN.

Git commit:

`bb80cf8 test: demonstrate GitOps configuration rollback`

Argo CD automatically reconciled the change, and the live development ConfigMap showed:

`LOG_LEVEL=WARN`

### Recovery

Reverted the test commit using Git:

`b3ecd38 Revert "test: demonstrate GitOps configuration rollback"`

Argo CD automatically reconciled the reverted Git state.

Final verification:

`LOG_LEVEL=DEBUG`

This demonstrates Git-based rollback and automatic recovery without manually modifying Kubernetes resources.

Production was not changed during this rollback demonstration.

## 7. Verification commands

```bash
argocd app list

argocd app get reelradar-dev
argocd app get reelradar-staging
argocd app get reelradar-prod

kubectl get deployments -n dev
kubectl get deployments -n staging
kubectl get deployments -n prod

kubectl get configmap reelradar-config -n dev -o yaml
kubectl get configmap reelradar-config -n staging -o yaml
kubectl get configmap reelradar-config -n prod -o yaml
```

Final Argo CD status:

| Application | Sync status | Health | Policy |
|---|---|---|---|
| reelradar-dev | Synced | Healthy | Automated |
| reelradar-staging | Synced | Healthy | Automated |
| reelradar-prod | Synced | Healthy | Manual |

## 8. Operational considerations

- Git is the source of truth for the deployed Helm configuration.
- Production synchronization is deliberately manual.
- Kubernetes secrets are maintained outside Git.
- Argo CD manages the deployed Kubernetes resources.
- Configuration changes are tracked through Git commits.
- Git revert provides an auditable recovery mechanism.

## 9. Infrastructure scope and limitations

This implementation uses a local kind Kubernetes cluster.

Floci was used in the previous milestone to simulate selected AWS services, and Terraform was used to provision a local S3-compatible bucket.

This project does not deploy to a real AWS EKS cluster. It does not demonstrate a real AWS production environment, and the local kind cluster must not be represented as EKS.

Argo CD was installed using the standard non-HA installation intended for evaluation and learning.

## 10. Day 12 outcome

Implemented and verified:

- Argo CD installation and local access.
- Git repository integration.
- Three environment-specific Argo CD Applications.
- Helm-based GitOps deployment.
- Automated development and staging synchronization.
- Manually approved production synchronization.
- Git-based rollback and automatic reconciliation.
- Application health and Kubernetes workload verification


