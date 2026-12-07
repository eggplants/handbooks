# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [What Kubernetes is](intro/README.md)
  - [Cluster components](intro/components.md)
  - [Requirements](intro/requirements.md)
  - [Installing `kubectl`](intro/kubectl.md)
  - [Setting up a cluster with k3s](intro/k3s.md)
- [Basic usage](basics/README.md)
  - [`kubectl run`: run a Pod](basics/pod.md)
  - [`kubectl get` / `kubectl describe` / `kubectl logs`: inspect the state](basics/inspect.md)
  - [`kubectl create deployment` / `kubectl scale`: maintain the number of Pods](basics/deployment.md)
  - [`kubectl expose`: give clients a stable destination with a Service](basics/service.md)

## Part 2: Manifests and `kubectl`

- [Declaring state with manifests](manifest/README.md)
  - [`kubectl apply` / `kubectl diff`: apply the declared state](manifest/apply.md)
  - [`kubectl explain` / `kubectl api-resources`: look up how to write a manifest](manifest/explain.md)
  - [Labels and selectors](manifest/labels.md)
  - [Namespaces](manifest/namespaces.md)
  - [`-o` / `-l` / `--sort-by`: shape the output](manifest/output.md)
  - [`kubectl config`: kubeconfig and contexts](manifest/kubeconfig.md)

## Part 3: Running applications

- [Pods, ReplicaSets, and Deployments](workloads/README.md)
  - [`kubectl rollout`: rolling updates and rollbacks](workloads/rollout.md)
  - [`startupProbe` / `readinessProbe` / `livenessProbe`: report startup and readiness](workloads/probes.md)
  - [`resources`: allocate CPU and memory](workloads/resources.md)
  - [Job / CronJob: run work that finishes](workloads/jobs.md)
  - [DaemonSet: run on every node](workloads/daemonset.md)
  - [StatefulSet: keep names and storage stable](workloads/statefulset.md)
- [Scheduling and scaling](scheduling/README.md)
  - [`nodeSelector` / `affinity` / `tolerations`: decide which node a Pod runs on](scheduling/placement.md)
  - [`kubectl cordon` / `kubectl drain`: maintain a node](scheduling/drain.md)
  - [`kubectl autoscale`: add Pods as the load grows](scheduling/autoscale.md)

## Part 4: Networking, configuration, and storage

- [Services and networking](network/README.md)
  - [DNS names for Services](network/dns.md)
  - [NodePort and LoadBalancer](network/exposure.md)
  - [Ingress: expose an application over HTTP](network/ingress.md)
  - [NetworkPolicy: restrict traffic between Pods](network/policy.md)
- [ConfigMaps and Secrets](config/README.md)
  - [ConfigMap: keep configuration outside the Pod](config/configmap.md)
  - [Secret: pass secret values](config/secret.md)
- [Storage](storage/README.md)
  - [PersistentVolumeClaim: use storage that persists](storage/pvc.md)
- [Access control](rbac/README.md)
  - [ServiceAccount and Role: give a Pod permissions](rbac/serviceaccount.md)
  - [`kubectl auth can-i`: check permissions](rbac/can-i.md)

## Part 5: Troubleshooting

- [Investigation tools](debug/README.md)
  - [`kubectl exec` / `kubectl port-forward`: get into a running Pod](debug/exec.md)
  - [`kubectl debug`: add a container for investigation](debug/debug.md)
- [Finding a cause by symptom](symptoms/README.md)
  - [A Pod stuck in Pending](symptoms/pending.md)
  - [`ImagePullBackOff` and `CrashLoopBackOff`](symptoms/backoff.md)
  - [Cannot reach a Service](symptoms/unreachable.md)

## Part 6: Managing manifests

- [Kustomize: bases and overlays](kustomize/README.md)
- [What Helm is](helm/README.md)
  - [Installing Helm](helm/install.md)
  - [`helm install` / `helm upgrade` / `helm rollback`: manage releases](helm/release.md)
  - [`helm create` / `helm template`: write a chart](helm/chart.md)
  - [`helm repo` / `helm push`: distribute charts](helm/repo.md)

## Part 7: k3s

- [How k3s is organized](k3s/README.md)
  - [`config.yaml`: put startup options in a configuration file](k3s/config.md)
  - [Automatic manifest deployment and HelmChart](k3s/manifests.md)
  - [Adding nodes, backups, and upgrades](k3s/operations.md)

## Part 8: Argo CD

- [GitOps and Argo CD](argocd/README.md)
  - [Installing Argo CD](argocd/install.md)
  - [Application: sync manifests from Git](argocd/application.md)
  - [`automated` / `prune` / `selfHeal`: sync automatically](argocd/sync-policy.md)
  - [Helm, Kustomize, App of Apps, and ApplicationSet](argocd/tools.md)

## Part 9: Recipes

- [Processing lists with `kubectl` and `jq`](recipes/jq.md)
- [Publishing a web app](recipes/web-app.md)
- [Applying Git changes with Argo CD](recipes/gitops.md)

## Appendix

- [`kubectl` command cheat sheet](appendix/kubectl.md)
- [Environment variables and configuration files](appendix/env.md)
