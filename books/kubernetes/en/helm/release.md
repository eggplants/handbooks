# `helm install` / `helm upgrade` / `helm rollback`: manage releases

You use a published chart to install an application into the cluster. You update it by changing the values, and if there is a problem, you go back to the previous version. Here you use the chart for podinfo, a lightweight web application.

## Adding a repository and finding a chart

Add a chart repository under a name. `helm repo update` fetches the repository index again.

```console
$ helm repo add podinfo https://stefanprodan.github.io/podinfo
"podinfo" has been added to your repositories
$ helm repo update
Hang tight while we grab the latest from your chart repositories...
...Successfully got an update from the "podinfo" chart repository
Update Complete. ⎈Happy Helming!⎈
$ helm search repo podinfo
NAME           	CHART VERSION	APP VERSION	DESCRIPTION
podinfo/podinfo	6.17.0       	6.17.0     	Podinfo Helm chart for Kubernetes
```

`helm search repo` searches the charts in the repositories you added. `CHART VERSION` is the chart's version, and `APP VERSION` is the version of the application that the chart installs. You can also search for published charts at <https://artifacthub.io>.

`helm show values` shows the values that a chart accepts.

```console
$ helm show values podinfo/podinfo --version 6.17.0 | sed -n 1,16p
# Default values for podinfo.

replicaCount: 1
logLevel: info
host: #0.0.0.0
backend: #http://backend-podinfo:9898/echo
backends: []

image:
  repository: ghcr.io/stefanprodan/podinfo
  tag: 6.17.0
  pullPolicy: IfNotPresent
  pullSecrets: []

prefix: /
```

## `helm install`: install a chart

You install with `helm install RELEASE-NAME CHART`. `--set` overrides values. `--namespace` specifies the namespace to install into, and `--create-namespace` creates it if it does not exist. `--version` pins the chart's version. `--wait` waits until the resources are ready.

```console
$ helm install web podinfo/podinfo --version 6.17.0 --namespace demo --create-namespace --set replicaCount=2 --wait
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:12 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
```

`STATUS: deployed` and `REVISION: 1` in the output are the state of the release. `NOTES` is a usage memo that the chart prints at its author's direction. You can look at the installed resources with `kubectl`.

```console
$ kubectl get all --namespace demo
NAME                               READY   STATUS    RESTARTS   AGE
pod/web-podinfo-864975cbdc-ngx8w   1/1     Running   0          2s
pod/web-podinfo-864975cbdc-rm9rw   1/1     Running   0          2s

NAME                  TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)             AGE
service/web-podinfo   ClusterIP   10.43.67.148   <none>        9898/TCP,9999/TCP   2s

NAME                          READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web-podinfo   2/2     2            2           2s

NAME                                     DESIRED   CURRENT   READY   AGE
replicaset.apps/web-podinfo-864975cbdc   2         2         2       2s
```

You check the list of releases, their state, and the values you passed with `helm` commands.

```console
$ helm list --namespace demo
NAME	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART         	APP VERSION
web 	demo     	1       	2026-12-07 10:34:12.171890936 +0900 JST	deployed	podinfo-6.17.0	6.17.0
$ helm get values web --namespace demo
USER-SUPPLIED VALUES:
replicaCount: 2
```

`helm get values` prints only the values you overrode, for example with `--set`. To include the chart's default values as well, add `--all`. `helm get manifest` prints the manifests that were applied to the cluster.

## `helm upgrade`: update the values or the chart

Update with the number of Pods set to 3. `--reuse-values` carries over the previous release's values. Without it, values that you did not pass with `--set` return to the chart's defaults.

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo --reuse-values --set replicaCount=3 --wait
Release "web" has been upgraded. Happy Helming!
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:14 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 2
DESCRIPTION: Upgrade complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	deployed  	podinfo-6.17.0	6.17.0     	Upgrade complete
```

`REVISION` became 2. When there are many values, pass a values file with `-f` (`--values`) instead of listing `--set` options. With several `-f` options, the later ones take priority.

```yaml
replicaCount: 3
ui:
  message: hello from Helm
```

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo -f values-prod.yaml --wait
Release "web" has been upgraded. Happy Helming!
NAME: web
LAST DEPLOYED: Mon Dec  7 10:34:26 2026
NAMESPACE: demo
STATUS: deployed
REVISION: 3
DESCRIPTION: Upgrade complete
NOTES:
1. Get the application URL by running these commands:
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl -n demo port-forward deploy/web-podinfo 8080:9898
$ helm get values web --namespace demo
USER-SUPPLIED VALUES:
replicaCount: 3
ui:
  message: hello from Helm
```

`helm upgrade --install` means "install if there is no release, update if there is". When you automate a procedure, the cluster ends in the same final state no matter how many times you run the same command (the revision number does increase).

## `helm rollback`: go back to a previous revision

`helm rollback RELEASE-NAME REVISION` goes back to the contents of the specified revision.

```console
$ helm rollback web 1 --namespace demo --wait
Rollback was a success! Happy Helming!
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
3       	Mon Dec  7 10:34:26 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
4       	Mon Dec  7 10:34:40 2026	deployed  	podinfo-6.17.0	6.17.0     	Rollback to 1
$ kubectl get deployment web-podinfo --namespace demo
NAME          READY   UP-TO-DATE   AVAILABLE   AGE
web-podinfo   2/2     2            2           30s
```

The rollback applied revision 1 as a new revision, 4. Revision numbers only go up.

## Rolling back a failed update automatically

`--wait` and `--timeout` set how long to wait until the resources are ready. With `--rollback-on-failure`, a failure puts the release back in its state before the update. Try making an update fail by specifying an image tag that does not exist.

```console
$ helm upgrade web podinfo/podinfo --version 6.17.0 --namespace demo --reuse-values --set image.tag=no-such-tag --wait --timeout 40s --rollback-on-failure
level=WARN msg="upgrade failed" name=web error="resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination: 1\ncontext deadline exceeded"
Error: UPGRADE FAILED: release web failed, and has been rolled back due to rollback-on-failure being set: resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination: 1
context deadline exceeded
$ helm history web --namespace demo
REVISION	UPDATED                 	STATUS    	CHART         	APP VERSION	DESCRIPTION
1       	Mon Dec  7 10:34:12 2026	superseded	podinfo-6.17.0	6.17.0     	Install complete
2       	Mon Dec  7 10:34:14 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
3       	Mon Dec  7 10:34:26 2026	superseded	podinfo-6.17.0	6.17.0     	Upgrade complete
4       	Mon Dec  7 10:34:40 2026	superseded	podinfo-6.17.0	6.17.0     	Rollback to 1
5       	Mon Dec  7 10:34:42 2026	failed    	podinfo-6.17.0	6.17.0     	Upgrade "web" failed: resource Deployment/demo/web-podinfo not ready. status: InProgress, message: Pending termination...
6       	Mon Dec  7 10:35:22 2026	deployed  	podinfo-6.17.0	6.17.0     	Rollback to 4
$ kubectl get pods --namespace demo
NAME                           READY   STATUS    RESTARTS   AGE
web-podinfo-864975cbdc-57l2h   1/1     Running   0          11s
web-podinfo-864975cbdc-vv7r4   1/1     Running   0          54s
```

The update hit its deadline after 40 seconds and failed (`failed` for revision 5). Helm applied the state from before the update as a new revision, 6 (`Rollback to 4`), and went back. The Pods are back at the previous version.

## `helm uninstall`: delete a release

```console
$ helm uninstall web --namespace demo
release "web" uninstalled
$ kubectl get all --namespace demo
No resources found in demo namespace.
$ kubectl get namespace demo
NAME   STATUS   AGE
demo   Active   86s
```

`helm uninstall` deletes the resources that the release manages. A namespace that you created with `--create-namespace` is not deleted and remains. The release record is deleted too, so you can no longer roll back. To delete only the resources and keep the record, add `--keep-history`.
