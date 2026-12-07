# `-o` / `-l` / `--sort-by`: shape the output

The default table from `kubectl get` is enough for a person to look at, but not enough for passing to a script or extracting specific values. You change the shape of the table, narrow it down to what you need, and sort it. You specify these three things with options. This section also covers `-w`, which keeps watching for changes.

The examples in this section use a Deployment that runs three nginx Pods.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
```

## `-o`: choose the output format

`-o` (`--output`) chooses the output format.

| Format | Output |
|---|---|
| Not specified | A table for people to read |
| `wide` | The table with extra columns (such as the Pod's IP address and node) |
| `yaml` / `json` | The whole resource |
| `name` | Only the name, in the form `kind/name` |
| `jsonpath=template` | Extracts values |
| `custom-columns=column definitions` | A table whose columns you define |
| `go-template=template` | Formats with a Go template |

`-o name` prints one name per line, in the form `pod/name`. It suits building names to pass to other commands.

```console
$ kubectl get pods -o name
pod/web-689b9bdbdd-bzndm
pod/web-689b9bdbdd-jbxjz
pod/web-689b9bdbdd-pdbvw
```

## `-o jsonpath`: extract only the values

`-o jsonpath` specifies a location in the JSON and extracts only the values. When `kubectl get` prints several resources, the JSON lists them under `items`, so `.items[*]` points at all of them.

```console
$ kubectl get pods -o jsonpath='{.items[*].metadata.name}'
web-689b9bdbdd-bzndm web-689b9bdbdd-jbxjz web-689b9bdbdd-pdbvw
```

For a single resource, you can point at a field directly.

```console
$ kubectl get deployment web -o jsonpath='{.spec.template.spec.containers[0].image}'
nginx:1.29
```

`{range}` and `{end}` repeat once per resource. `{"\t"}` is a tab, and `{"\n"}` is a newline.

```console
$ kubectl get pods -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.status.podIP}{"\n"}{end}'
web-689b9bdbdd-bzndm	10.42.0.52
web-689b9bdbdd-jbxjz	10.42.0.51
web-689b9bdbdd-pdbvw	10.42.0.53
```

## `-o custom-columns`: define your own columns

`-o custom-columns` builds a table from `column name:JSON location` pairs separated by commas. You write the JSON location the same way as in `jsonpath`, but you do not write `.items[*]`.

```console
$ kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[0].image
NAME                   NODE    IMAGE
web-689b9bdbdd-bzndm   node1   nginx:1.29
web-689b9bdbdd-jbxjz   node1   nginx:1.29
web-689b9bdbdd-pdbvw   node1   nginx:1.29
```

## `-l` / `--field-selector`: narrow down the list

`-l`, which narrows by label, is explained in [Labels and selectors](labels.md). `--field-selector` narrows by the value of a resource field, not by label. Look for the Pods in `kube-system` that are not `Running`.

```console
$ kubectl get pods -n kube-system --field-selector status.phase!=Running
NAME                                 READY   STATUS      RESTARTS        AGE
helm-install-gateway-api-crd-79wmj   0/1     Completed   0               3m48s
helm-install-traefik-crd-tlhlp       0/1     Completed   0               3m48s
helm-install-traefik-xrql7           0/1     Completed   1 (3m38s ago)   3m48s
```

Pods whose names start with `helm-install-` belong to Jobs that finished their work, and their state is `Succeeded`. The `STATUS` column of `kubectl get` shows it as `Completed`. The fields you can use with `--field-selector` are fixed for each resource kind. For Pods, they include `metadata.name`, `metadata.namespace`, `spec.nodeName`, and `status.phase`.

## `--sort-by`: sort the list

The list from `kubectl get` is in name order. If you pass a JSON location to `--sort-by`, it sorts by that value. Sort the Pods in order of creation.

```console
$ kubectl run c --image=nginx:1.29
pod/c created
$ kubectl run b --image=nginx:1.29
pod/b created
$ kubectl run a --image=nginx:1.29
pod/a created
$ kubectl get pods -l '!app'
NAME   READY   STATUS              RESTARTS   AGE
a      0/1     ContainerCreating   0          0s
b      1/1     Running             0          1s
c      1/1     Running             0          2s
$ kubectl get pods -l '!app' --sort-by=.metadata.creationTimestamp
NAME   READY   STATUS              RESTARTS   AGE
c      1/1     Running             0          2s
b      1/1     Running             0          1s
a      0/1     ContainerCreating   0          0s
```

The first list is in name order (`a`, `b`, `c`), and the second is in order of creation (`c`, `b`, `a`). `-l '!app'` is a condition that selects the Pods without an `app` label, that is, only the three Pods created with `kubectl run`.

## `-w`: keep watching for changes

With `-w` (`--watch`), the command does not exit after it prints the list, and it adds a line each time a resource changes. Stop it with Ctrl+C. If you increase the number of Pods in another terminal, you see the new Pod move through `Pending`, `ContainerCreating`, and `Running`.

```console
$ kubectl get pods -l app=web -w
NAME                   READY   STATUS    RESTARTS   AGE
web-689b9bdbdd-bzndm   1/1     Running   0          3s
web-689b9bdbdd-jbxjz   1/1     Running   0          3s
web-689b9bdbdd-pdbvw   1/1     Running   0          3s
web-689b9bdbdd-s5rkl   0/1     Pending   0          0s
web-689b9bdbdd-s5rkl   0/1     Pending   0          0s
web-689b9bdbdd-s5rkl   0/1     ContainerCreating   0          0s
web-689b9bdbdd-s5rkl   0/1     ContainerCreating   0          1s
web-689b9bdbdd-s5rkl   1/1     Running             0          1s
```

The output above shows the changes when `kubectl scale deployment web --replicas=4` was run in another terminal. Each time a Pod is updated, a line for the same Pod can appear several times. With `--watch-only`, the command omits the initial list and prints only the changes.
