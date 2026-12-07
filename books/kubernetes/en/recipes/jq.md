# Processing lists with `kubectl` and `jq`

The table from `kubectl get` is enough for listing resources. But it is not suited to narrowing them by conditions or aggregating them, as in "only the Pods that restarted" or "the number of Pods per node". If you print `-o json` and process the result with `jq`, you can do both. `jq` is a tool that processes JSON on the command line.

The examples in this section were tried on a cluster that runs the following three resources (two Deployments and one Pod). The output also includes the Pods that k3s runs from the start.

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=3
deployment.apps/web created
$ kubectl create deployment api --image=nginx:1.28 --replicas=2
deployment.apps/api created
$ kubectl run crash --image=busybox:1.37 -- sh -c 'exit 1'
pod/crash created
```

## Finding Pods that restarted

Problem: from the Pods in all namespaces, you want to find the ones that restarted at least once, together with their restart counts.

```console
$ kubectl get pods -A -o json | jq -r '.items[] | select(.status.containerStatuses[0].restartCount > 0) | "\(.metadata.namespace)/\(.metadata.name)\t\(.status.containerStatuses[0].restartCount)"'
default/crash	2
kube-system/helm-install-traefik-xrql7	1
```

`-o json` prints the list of resources as an array under `items`. `.items[]` in `jq` takes the array one element at a time, and `select(…)` passes only the elements that match the condition. `"\(…)"` is the syntax for embedding a value in a string. `-r` prints strings without their quotes.

There are two things to watch. `.status.containerStatuses[0]` looks only at the first container. For a Pod with several containers, check all of them with `.status.containerStatuses[]`. Also, a Pod that has not started yet has no `containerStatuses`, so it does not match the condition and is silently excluded.

## The number of Pods per node

Problem: you want to know how many Pods are on each node.

```console
$ kubectl get pods -A -o json | jq -r '.items | group_by(.spec.nodeName)[] | "\(.[0].spec.nodeName)\t\(length)"'
node1	14
```

`group_by(.spec.nodeName)` splits the array into arrays per node name. This cluster has one node, so the result is also one line. If there are several nodes, one line appears per node. The command takes the node name from the first element of the group, `.[0]`, and the number of Pods from `length`.

## A list of the images in use

Problem: you want to list the images running in the cluster, sorted by how many are in use, most first.

```console
$ kubectl get pods -A -o json | jq -r '[.items[].spec.containers[].image] | group_by(.) | map({image: .[0], count: length}) | sort_by(-.count)[] | "\(.count)\t\(.image)"'
3	nginx:1.29
3	rancher/klipper-helm:v0.13.3-build20261021
2	nginx:1.28
2	rancher/klipper-lb:v0.4.17
1	busybox:1.37
1	rancher/local-path-provisioner:v0.0.37
1	rancher/mirrored-coredns-coredns:1.14.7
1	rancher/mirrored-library-traefik:3.7.15
1	rancher/mirrored-metrics-server:v0.9.0
```

The command collects the images of all the containers of all the Pods into one array, groups them by identical image, and counts them. `sort_by(-.count)` sorts by count in descending order. `jsonpath` has no grouping or sorting, so you cannot write this same aggregation with `jsonpath` alone. Use `jq` for aggregation and conditions, and `jsonpath` when you only extract values.

## Finding containers without `requests`

Problem: you want to find the containers that have no CPU `requests`.

```console
$ kubectl get pods -A -o json | jq -r '.items[] | .metadata as $m | .spec.containers[] | select(.resources.requests.cpu == null) | "\($m.namespace)/\($m.name)/\(.name)"'
default/api-778c4fcf69-pxrvr/nginx
default/api-778c4fcf69-ss5ml/nginx
default/crash/crash
default/web-689b9bdbdd-bx5qr/nginx
default/web-689b9bdbdd-l7hfp/nginx
default/web-689b9bdbdd-s5rlg/nginx
kube-system/local-path-provisioner-56c6584955-t8ck5/local-path-provisioner
kube-system/svclb-traefik-0468dc76-4vt8n/lb-tcp-80
kube-system/svclb-traefik-0468dc76-4vt8n/lb-tcp-443
kube-system/traefik-68df944ff7-lkx5q/traefik
```

`.metadata as $m` keeps the Pod's metadata in a variable, and the loop over the containers uses it. These results are the candidates for reviewing `requests`.

## Passing a list of names to another command

`-o name` prints one `kind/name` per line. This form suits passing to `xargs`. Print the last line of the log for each `web` Pod.

```console
$ kubectl get pods -l app=web -o name | xargs -n1 kubectl logs --tail=1 --prefix
[pod/web-689b9bdbdd-bx5qr/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 37
[pod/web-689b9bdbdd-l7hfp/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 36
[pod/web-689b9bdbdd-s5rlg/nginx] 2026/12/07 01:40:29 [notice] 1#1: start worker process 35
```

`xargs -n1` passes the names to `kubectl logs` one at a time.

## Using it on a large cluster

The JSON that you pass to `jq` can be large. `kubectl get pods -A -o json` returns every field of every Pod in all namespaces, so on a large cluster it takes time and the output is big. Narrow the list by namespace or label on the `kubectl` side first.
