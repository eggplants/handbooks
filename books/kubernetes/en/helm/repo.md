# `helm repo` / `helm push`: distribute charts

Once you have written a chart, you want to put it somewhere so that your team, or people in another cluster, can use it. There are two forms for the place. One is to put `index.yaml` and `.tgz` files on an HTTP server, and the other is to put them in a container registry as OCI artifacts.

## HTTP repositories

An HTTP repository is just a web server that serves `.tgz` files and their index, `index.yaml`. Try putting the skeleton chart from `helm create` in a repository.

```console
$ helm create hello
Creating hello
$ helm package hello
Successfully packaged chart and saved it to: /home/alice/k8s/hello-0.1.0.tgz
$ mkdir repo
$ mv hello-0.1.0.tgz repo/
$ helm repo index repo --url http://localhost:8099
$ cat repo/index.yaml
apiVersion: v1
entries:
  hello:
  - apiVersion: v2
    appVersion: 1.16.0
    created: "2026-12-07T10:35:47.749084456+09:00"
    description: A Helm chart for Kubernetes
    digest: 9a201f2c326a2cdd30802846911bc5afb312af19dd90ed963c998d68bda6e0ef
    name: hello
    type: application
    urls:
    - http://localhost:8099/hello-0.1.0.tgz
    version: 0.1.0
generated: "2026-12-07T10:35:47.748523489+09:00"
```

`helm repo index` creates `index.yaml` from the `.tgz` files in the directory. `--url` is the place from which charts are downloaded. Serve the directory with a simple web server and add it as a repository. The web server keeps running, so put it in the background or run it in a separate terminal.

```console
$ python3 -m http.server 8099 --directory repo
$ helm repo add local http://localhost:8099
"local" has been added to your repositories
$ helm search repo local
NAME       	CHART VERSION	APP VERSION	DESCRIPTION
local/hello	0.1.0        	1.16.0     	A Helm chart for Kubernetes
```

After you add it, you can use the repository with `helm install` by prefixing the chart name with the repository's name.

```console
$ helm install demo local/hello --namespace repo-demo --create-namespace --wait
NAME: demo
LAST DEPLOYED: Mon Dec  7 10:35:50 2026
NAMESPACE: repo-demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  export POD_NAME=$(kubectl get pods --namespace repo-demo -l "app.kubernetes.io/name=hello,app.kubernetes.io/instance=demo" -o jsonpath="{.items[0].metadata.name}")
  export CONTAINER_PORT=$(kubectl get pod --namespace repo-demo $POD_NAME -o jsonpath="{.spec.containers[0].ports[0].containerPort}")
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl --namespace repo-demo port-forward $POD_NAME 8080:$CONTAINER_PORT
$ helm list --namespace repo-demo
NAME	NAMESPACE	REVISION	UPDATED                               	STATUS  	CHART      	APP VERSION
demo	repo-demo	1       	2026-12-07 10:35:50.88707048 +0900 JST	deployed	hello-0.1.0	1.16.0
$ helm uninstall demo --namespace repo-demo
release "demo" uninstalled
```

When you update the chart and put a new `.tgz` there, rebuild the index with `helm repo index`. Users fetch the index again with `helm repo update` and find the new version.

## OCI registries

Helm can store charts in an OCI registry, the same kind that holds container images. No special index is needed, and you point to a chart with `oci://REGISTRY/PATH/CHART-NAME`. Here, you try it with a registry that you ran locally (`localhost:5000`). This registry does not use TLS, so the Helm commands add `--plain-http` to connect over HTTP. Do not add it for a registry that has TLS.

```console
$ docker run -d --name oci-registry -p 127.0.0.1:5000:5000 registry:2 > /dev/null
$ helm push repo/hello-0.1.0.tgz oci://localhost:5000/charts --plain-http
Pushed: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
```

With `helm push`, the chart's name and version were registered in the registry. You can read the chart's information with `helm show chart`. Pass the `oci://` URL and `--version` to `helm install`.

```console
$ helm show chart oci://localhost:5000/charts/hello --version 0.1.0 --plain-http
Pulled: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
apiVersion: v2
appVersion: 1.16.0
description: A Helm chart for Kubernetes
name: hello
type: application
version: 0.1.0
$ helm install demo oci://localhost:5000/charts/hello --version 0.1.0 --plain-http --namespace oci-demo --create-namespace --wait
Pulled: localhost:5000/charts/hello:0.1.0
Digest: sha256:d7555060bba8a605acbc4e9e1c5d12ec4393bca3b7b33904bf4cf289689410fe
NAME: demo
LAST DEPLOYED: Mon Dec  7 10:36:00 2026
NAMESPACE: oci-demo
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
NOTES:
1. Get the application URL by running these commands:
  export POD_NAME=$(kubectl get pods --namespace oci-demo -l "app.kubernetes.io/name=hello,app.kubernetes.io/instance=demo" -o jsonpath="{.items[0].metadata.name}")
  export CONTAINER_PORT=$(kubectl get pod --namespace oci-demo $POD_NAME -o jsonpath="{.spec.containers[0].ports[0].containerPort}")
  echo "Visit http://127.0.0.1:8080 to use your application"
  kubectl --namespace oci-demo port-forward $POD_NAME 8080:$CONTAINER_PORT
$ helm list --namespace oci-demo
NAME	NAMESPACE	REVISION	UPDATED                                	STATUS  	CHART      	APP VERSION
demo	oci-demo 	1       	2026-12-07 10:36:00.011964451 +0900 JST	deployed	hello-0.1.0	1.16.0
$ helm uninstall demo --namespace oci-demo
release "demo" uninstalled
```

You do not add an OCI registry with `helm repo add`. You specify the `oci://` URL for each chart. For a registry that requires authentication, log in first with `helm registry login REGISTRY-DOMAIN`. In Helm 4, you pass the domain name, not a URL, to log in.

## Before you distribute

`helm package --sign` can sign a chart. The signature lets the user verify with `helm install --verify` that the chart has not been tampered with. If you register a published chart at <https://artifacthub.io>, other people can find it. To verify with `--verify`, the signer's public key must be in the keyring that you specify with `--keyring`.
