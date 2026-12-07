# Labels and selectors

As resources accumulate in a cluster, you want to select "only the web Pods" or "only the production ones". Each resource has one name, so a name cannot select several resources at once. The names of the Pods that a Deployment creates also contain a random string. Kubernetes selects resources by the labels you attach to them.

## Adding labels

A label is a key-value pair written in a resource's `metadata.labels`. Create four Pods and attach labels to each.

```console
$ kubectl run web1 --image=nginx:1.29 --labels=app=web,tier=front
pod/web1 created
$ kubectl run web2 --image=nginx:1.29 --labels=app=web,tier=front
pod/web2 created
$ kubectl run api1 --image=nginx:1.29 --labels=app=api,tier=back
pod/api1 created
$ kubectl run db1 --image=nginx:1.29 --labels=app=db,tier=back
pod/db1 created
$ kubectl get pods --show-labels
NAME   READY   STATUS    RESTARTS   AGE   LABELS
api1   1/1     Running   0          1s    app=api,tier=back
db1    1/1     Running   0          1s    app=db,tier=back
web1   1/1     Running   0          1s    app=web,tier=front
web2   1/1     Running   0          1s    app=web,tier=front
```

`--show-labels` shows all the labels. To show only specific labels as columns, pass the keys to `-L`.

```console
$ kubectl get pods -L app,tier
NAME   READY   STATUS    RESTARTS   AGE   APP   TIER
api1   1/1     Running   0          1s    api   back
db1    1/1     Running   0          1s    db    back
web1   1/1     Running   0          1s    web   front
web2   1/1     Running   0          1s    web   front
```

A label key is either a name alone or written in the form `prefix/name`. The name is at most 63 characters, starts and ends with an alphanumeric character, and may contain `-`, `_`, and `.` in between. The value is also at most 63 characters and follows the same rules. The prefix is in the form of a DNS subdomain and is at most 253 characters. Prefixes that begin with `kubernetes.io/` and `k8s.io/` are reserved for the core of Kubernetes.

`app.kubernetes.io/` is not reserved, and it is a prefix that is recommended for label keys. Names such as `app.kubernetes.io/name` exist so that several tools that inspect the same resource can read the labels with the same meaning.

## `-l`: select by label

`kubectl get -l` prints only the resources that match the label condition.

```console
$ kubectl get pods -l app=web
NAME   READY   STATUS    RESTARTS   AGE
web1   1/1     Running   0          1s
web2   1/1     Running   0          1s
$ kubectl get pods -l tier=back
NAME   READY   STATUS    RESTARTS   AGE
api1   1/1     Running   0          1s
db1    1/1     Running   0          1s
```

You can write conditions in the following forms.

| Syntax | Meaning |
|---|---|
| `app=web` | The value of `app` is `web` |
| `app!=web` | The value of `app` is not `web`, or there is no `app` label |
| `app in (web,api)` | The value of `app` is `web` or `api` |
| `app notin (web,api)` | The value of `app` is neither `web` nor `api`, or there is no `app` label |
| `app` | There is a label named `app` |
| `!app` | There is no label named `app` |

If you separate conditions with commas, it selects the resources that satisfy all of them.

```console
$ kubectl get pods -l 'app in (web,api),tier=front'
NAME   READY   STATUS    RESTARTS   AGE
web1   1/1     Running   0          1s
web2   1/1     Running   0          1s
```

`-l` also works with other operations, such as `kubectl delete` and `kubectl logs`. For example, `kubectl delete pods -l tier=back` deletes all the Pods with `tier=back` at once.

## `kubectl label`: change labels

You change the labels of an existing resource with `kubectl label`. To add a new key, pass `key=value`. To change a value, you need `--overwrite`. To remove a key, add `-` after the key.

```console
$ kubectl label pod web1 env=prod
pod/web1 labeled
$ kubectl label pod web1 env=staging --overwrite
pod/web1 labeled
$ kubectl label pod web1 env-
pod/web1 unlabeled
```

## Connecting resources with selectors

Labels are also used when one resource selects other resources. A Service selects the Pods it sends traffic to by the labels in `spec.selector`. A Deployment also selects the Pods that it manages with `spec.selector`. In that case, the labels of the Pod template (`template`) it creates must match the Deployment's `selector`. If they do not match, the Deployment cannot recognize the Pods it created as its own, so the creation itself is rejected.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: frontend
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
```

```console
$ kubectl apply -f bad.yaml
The Deployment "web" is invalid: spec.template.metadata.labels: Invalid value: {"app":"frontend"}: `selector` does not match template `labels`
```

In the `selector` of a Deployment and similar resources, besides `matchLabels` you can write conditions with the operators `In`, `NotIn`, `Exists`, and `DoesNotExist` in `matchExpressions`.

```yaml
selector:
  matchExpressions:
    - key: tier
      operator: In
      values: [front, back]
```

## Changing a label to detach a Pod

When just one Pod behaves strangely, you sometimes want to investigate it without deleting it, detached from the Service and the Deployment. If you change the Pod's `app` label to a different value, you can detach it.

```console
$ kubectl delete pod web1 web2 api1 db1
pod "web1" deleted from default namespace
pod "web2" deleted from default namespace
pod "api1" deleted from default namespace
pod "db1" deleted from default namespace
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl expose deployment web --port=80
service/web exposed
$ kubectl label pod/web-689b9bdbdd-fcwvk app=debug --overwrite
pod/web-689b9bdbdd-fcwvk labeled
$ kubectl get pods --show-labels
NAME                   READY   STATUS              RESTARTS   AGE   LABELS
web-689b9bdbdd-dgzkw   0/1     ContainerCreating   0          0s    app=web,pod-template-hash=689b9bdbdd
web-689b9bdbdd-fcwvk   1/1     Running             0          1s    app=debug,pod-template-hash=689b9bdbdd
web-689b9bdbdd-n2v49   1/1     Running             0          1s    app=web,pod-template-hash=689b9bdbdd
web-689b9bdbdd-v7gd4   1/1     Running             0          1s    app=web,pod-template-hash=689b9bdbdd
```

The ReplicaSet judged that the Pods with `app=web` had dropped to two and created a new Pod. The Pod whose label you changed was not deleted, and it is also out of the Service's destinations.

```console
$ kubectl get endpointslices -l kubernetes.io/service-name=web
NAME        ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
web-kt2zl   IPv4          80      10.42.0.43,10.42.0.44,10.42.0.45   1s
```

After the new Pod is ready, `ENDPOINTS` lists only the IP addresses of the three Pods with `app=web`, and the IP address of the Pod you changed to `app=debug` is not included. When you finish investigating, delete that Pod with `kubectl delete`.

## Annotations

Annotations are similar to labels. You write them as key-value pairs in `metadata.annotations`. Unlike labels, they cannot be used in selectors, and their values can be long strings. You use them to leave additional information on a resource for tools or people to read.

```console
$ kubectl annotate pod/web-689b9bdbdd-fcwvk description='A Pod detached by changing its label'
pod/web-689b9bdbdd-fcwvk annotated
$ kubectl get pod/web-689b9bdbdd-fcwvk -o jsonpath='{.metadata.annotations}'
{"description":"A Pod detached by changing its label"}
```
