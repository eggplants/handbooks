# `helm create` / `helm template`: write a chart

You turn your own application into a Helm chart. You pull the manifest's values out into `values.yaml` so that you can swap them for each environment. A chart is a directory, and `helm create` generates a skeleton for it.

## The structure of a chart

```console
$ helm create hello
Creating hello
$ find hello -type f | sort
hello/Chart.yaml
hello/.helmignore
hello/templates/deployment.yaml
hello/templates/_helpers.tpl
hello/templates/hpa.yaml
hello/templates/httproute.yaml
hello/templates/ingress.yaml
hello/templates/NOTES.txt
hello/templates/serviceaccount.yaml
hello/templates/service.yaml
hello/templates/tests/test-connection.yaml
hello/values.yaml
```

| File | Content |
|---|---|
| `Chart.yaml` | The chart's name, version, and description |
| `values.yaml` | The values the chart accepts, and their defaults |
| `templates/` | Manifest templates |
| `templates/_helpers.tpl` | Shared parts that the templates call |
| `templates/NOTES.txt` | A note shown after installation |
| `templates/tests/` | Resources for checks that you run with `helm test` |
| `.helmignore` | Files that are not bundled into the chart |

The skeleton from `helm create` contains a full set of resources, including a Deployment, a Service, an Ingress, and an HPA, and it is large to read. Here, to see how the mechanism works, you delete the contents of `templates/` and write a small chart in its place.

```console
$ rm -r hello/templates
$ mkdir hello/templates
```

Write the chart's information in `Chart.yaml`. `version` is the chart's version, and `appVersion` is the version of the application that the chart installs.

```yaml
apiVersion: v2
name: hello
description: A small nginx chart
type: application
version: 0.1.0
appVersion: "1.29"
```

Write the default values in `values.yaml`.

```yaml
replicaCount: 1
image:
  repository: nginx
  tag: "1.29"
service:
  port: 80
resources: {}
```

## Writing templates

Templates use the Go template syntax, and you write the places where values are inserted with `{{ … }}`. `.Values` is the values from `values.yaml`, `.Release` is information about the release (its name, namespace, and so on), and `.Chart` is the contents of `Chart.yaml`.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ .Release.Name }}-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: {{ .Release.Name }}
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: {{ .Release.Name }}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: {{ .Release.Name }}
    spec:
      containers:
        - name: nginx
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
```

```yaml
apiVersion: v1
kind: Service
metadata:
  name: {{ .Release.Name }}-hello
spec:
  selector:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: {{ .Release.Name }}
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
```

The `-` in `{{-` is syntax that removes the whitespace and newline before it. `with .Values.resources` outputs its contents only when `resources` is not empty. `toYaml . | nindent 12` turns the value into YAML, indents it by 12 characters, and starts it on a new line. With the default value of `{}`, the `resources` line is not output.

## `helm template` and `helm lint`: check before you install

`helm template` expands the templates and prints the manifests without doing anything to the cluster. You pass `RELEASE-NAME` and `CHART-PATH`.

```console
$ helm template demo ./hello
---
# Source: hello/templates/service.yaml
apiVersion: v1
kind: Service
metadata:
  name: demo-hello
spec:
  selector:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
  ports:
    - port: 80
      targetPort: 80

---
# Source: hello/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
spec:
  replicas: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: demo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: demo
    spec:
      containers:
        - name: nginx
          image: "nginx:1.29"
```

If you change values with `--set` or `-f`, you can see the changed result. `--show-only` prints only the specified template.

```console
$ helm template demo ./hello --set replicaCount=3 --set resources.requests.cpu=100m --show-only templates/deployment.yaml
---
# Source: hello/templates/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: demo-hello
  labels:
    app.kubernetes.io/name: hello
    app.kubernetes.io/instance: demo
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: hello
      app.kubernetes.io/instance: demo
  template:
    metadata:
      labels:
        app.kubernetes.io/name: hello
        app.kubernetes.io/instance: demo
    spec:
      containers:
        - name: nginx
          image: "nginx:1.29"
          resources:
            requests:
              cpu: 100m
```

Because you passed a value for `resources`, the `resources` block appears, and `replicas` is 3. `helm lint` checks how the chart is written.

```console
$ helm lint hello
==> Linting hello
[INFO] Chart.yaml: icon is recommended

1 chart(s) linted, 0 chart(s) failed
```

If a template has a mistake, `helm template` fails with an error. If you refer to a nonexistent value in a nested way, you get the following.

```console
$ sed -i 's/.Values.image.repository/.Values.imag.repository/' hello/templates/deployment.yaml
$ helm template demo ./hello
Error: hello/templates/deployment.yaml:22:28
  executing "hello/templates/deployment.yaml" at <.Values.imag.repository>:
    nil pointer evaluating interface {}.repository

Use --debug flag to render out invalid YAML
$ sed -i 's/.Values.imag.repository/.Values.image.repository/' hello/templates/deployment.yaml
```

The error shows the file name and line and the wrong expression. `.Values.imag` does not exist, and reading `repository` below it failed.

## `helm install` and `helm package`

You can install the chart you made as it is with `helm install RELEASE-NAME ./hello`. To distribute it, bundle it into a `.tgz` file with `helm package`. The file name is `CHART-NAME-VERSION.tgz`.

```console
$ helm package hello
Successfully packaged chart and saved it to: /home/alice/k8s/hello-0.1.0.tgz
```

## Depending on other charts

When a chart depends on another chart, you write it in `dependencies` in `Chart.yaml`. Here, `hello` uses the `podinfo` chart.

```yaml
apiVersion: v2
name: hello
description: A small nginx chart
type: application
version: 0.1.0
appVersion: "1.29"
dependencies:
  - name: podinfo
    version: 6.17.0
    repository: https://stefanprodan.github.io/podinfo
```

`helm dependency update` downloads the charts it depends on into `charts/`. The versions it fetched are recorded in `Chart.lock`.

```console
$ helm dependency update hello
Getting updates for unmanaged Helm repositories...
...Successfully got an update from the "https://stefanprodan.github.io/podinfo" chart repository
Saving 1 charts
Downloading podinfo from repo https://stefanprodan.github.io/podinfo
Deleting outdated charts
$ helm dependency list hello
NAME   	VERSION	REPOSITORY                            	STATUS
podinfo	6.17.0 	https://stefanprodan.github.io/podinfo	ok
$ ls hello hello/charts
hello:
Chart.lock
charts
Chart.yaml
templates
values.yaml

hello/charts:
podinfo-6.17.0.tgz
```

To pass values to a dependency, write them in `values.yaml` under a key named after the dependency chart (`podinfo`), in a `podinfo:` block. The next example passes the same value with `--set podinfo.replicaCount=2`. The result of `helm template` includes resources from both `hello` and `podinfo`, and the `replicas` of the `podinfo` Deployment is 2. `kind: Pod` is a test Pod that `helm test` uses.

```console
$ helm template demo ./hello --set podinfo.replicaCount=2 | grep -E '^# Source|^kind:|replicas:'
# Source: hello/charts/podinfo/templates/service.yaml
kind: Service
# Source: hello/templates/service.yaml
kind: Service
# Source: hello/charts/podinfo/templates/deployment.yaml
kind: Deployment
  replicas: 2
# Source: hello/templates/deployment.yaml
kind: Deployment
  replicas: 1
# Source: hello/charts/podinfo/templates/tests/grpc.yaml
kind: Pod
# Source: hello/charts/podinfo/templates/tests/jwt.yaml
kind: Pod
# Source: hello/charts/podinfo/templates/tests/service.yaml
kind: Pod
```
