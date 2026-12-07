# `kubectl apply` / `kubectl diff`: apply the declared state

You want to change `replicas` in a manifest from 2 to 3 and apply the change to the cluster. You can run the same command that you used to create it. `kubectl apply` creates the resource if it does not exist and, if it does, updates it to match what you wrote.

## `kubectl apply -f`: one command for both creating and updating

Prepare the same Deployment manifest as in the previous section.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
```

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl apply -f web.yaml
deployment.apps/web unchanged
```

The first run says `created`, and if you run it again without changing the contents, it says `unchanged`. Repeating the same command without changing the file or the cluster gives the same result.

Besides a file, `-f` accepts a directory (every `.yaml`, `.yml`, and `.json` file in it is applied), a URL, and standard input (`-f -`). To read the subdirectories below a directory too, add `-R`.

`kubectl create -f` also creates resources from a manifest. But it cannot update a resource that already exists, and it fails with an error.

```console
$ kubectl create -f web.yaml
Error from server (AlreadyExists): error when creating "web.yaml": deployments.apps "web" already exists
```

## `kubectl diff`: see the difference before applying

Change `replicas` to 3. If you run `kubectl diff` before `kubectl apply`, you can see the difference between the cluster's current state and the state after applying.

```console
$ sed -i 's/replicas: 2/replicas: 3/' web.yaml
$ kubectl diff -f web.yaml
diff -u -N /tmp/LIVE-2807675388/apps.v1.Deployment.default.web /tmp/MERGED-1801688861/apps.v1.Deployment.default.web
--- /tmp/LIVE-2807675388/apps.v1.Deployment.default.web	2026-12-07 10:08:52.303697615 +0900
+++ /tmp/MERGED-1801688861/apps.v1.Deployment.default.web	2026-12-07 10:08:52.303697615 +0900
@@ -6,14 +6,14 @@
     kubectl.kubernetes.io/last-applied-configuration: |
       {"apiVersion":"apps/v1","kind":"Deployment","metadata":{"annotations":{},"name":"web","namespace":"default"},"spec":{"replicas":2,"selector":{"matchLabels":{"app":"web"}},"template":{"metadata":{"labels":{"app":"web"}},"spec":{"containers":[{"image":"nginx:1.29","name":"nginx"}]}}}}
   creationTimestamp: "2026-12-07T01:08:52Z"
-  generation: 1
+  generation: 2
   name: web
   namespace: default
   resourceVersion: "1516"
   uid: dde3f811-928b-44d1-8b1d-f061243fc234
 spec:
   progressDeadlineSeconds: 600
-  replicas: 2
+  replicas: 3
   revisionHistoryLimit: 10
   selector:
     matchLabels:
```

`-` lines are the current state, and `+` lines are the state after applying. Besides `replicas`, the value of `generation` also changes. `generation` is a counter that Kubernetes increments every time `spec` is updated. `kubectl diff` exits with status 1 if there is a difference and 0 if there is none, so you can build a "check the difference, then apply" step into a script.

`--dry-run=server` asks the API server to apply the change, but it only validates and does not save. Like `kubectl diff`, it does not actually change anything.

```console
$ kubectl apply -f web.yaml --dry-run=server
deployment.apps/web configured (server dry run)
$ kubectl apply -f web.yaml
deployment.apps/web configured
```

## How fields you did not write are handled

`kubectl apply` records what it passed in the previous `kubectl apply` in an annotation on the resource called `kubectl.kubernetes.io/last-applied-configuration`. At the next `kubectl apply`, it compares the previous record, this time's file, and the cluster's current values to decide which parts to change.

- A field written in this time's file is rewritten to the file's value if it differs from the cluster's current value.
- A field that was written last time and removed from this time's file is also removed from the cluster.
- A field that was written in neither is left alone.

**A field you wrote in the file returns to the file's value at the next `kubectl apply`, even if you changed it by other means.** Even if you set `replicas` to 5 with `kubectl scale`, if the file says `replicas: 3`, the next `kubectl apply` puts it back to 3.

```console
$ kubectl scale deployment web --replicas=5
deployment.apps/web scaled
$ kubectl apply -f web.yaml
deployment.apps/web configured
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

If you remove `replicas` from the file, it was written last time and is not written this time, so `replicas` is also removed from the cluster. The default value when you omit `replicas` is 1, so the number of Pods becomes 1.

```console
$ sed -i '/replicas: 3/d' web.yaml
$ kubectl apply -f web.yaml
deployment.apps/web configured
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
1
```

If you then use `kubectl scale`, `replicas` is no longer written in the file, so `kubectl apply` leaves the 5 alone. When another mechanism changes the number of Pods, as an HPA does, do not write `replicas` in the manifest. The [`kubectl autoscale`: add Pods as the load grows](../scheduling/autoscale.md) section explains HPAs.

```console
$ kubectl scale deployment web --replicas=5
deployment.apps/web scaled
$ kubectl apply -f web.yaml
deployment.apps/web unchanged
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
5
```

## `--server-side`: let the server track who wrote each field

So far, `kubectl apply` has left the previous contents in an annotation and has computed the difference in `kubectl`. With `--server-side`, you leave the computation of the difference to the API server. For each field, the API server records who wrote the value (the field manager).

If you try to overwrite a field that a different field manager wrote with `kubectl apply --server-side`, you are told about a conflict. The current `replicas` is the 5 that the preceding `kubectl scale` wrote. Add `replicas: 3` to the file and try a server-side apply.

```console
$ sed -i 's/^spec:/spec:\n  replicas: 3/' web.yaml
$ kubectl apply --server-side -f web.yaml
error: Apply failed with 1 conflict: conflict with "kubectl" with subresource "scale" using apps/v1: .spec.replicas
Please review the fields above--they currently have other managers. Here
are the ways you can resolve this warning:
* If you intend to manage all of these fields, please re-run the apply
  command with the `--force-conflicts` flag.
* If you do not intend to manage all of the fields, please edit your
  manifest to remove references to the fields that should keep their
  current managers.
* You may co-own fields by updating your manifest to match the existing
  value; in this case, you'll become the manager if the other manager(s)
  stop managing the field (remove it from their configuration).
See https://kubernetes.io/docs/reference/using-api/server-side-apply/#conflicts
```

The message reports that the field manager of `replicas` is `kubectl` (the `scale` subresource). When it is fine to overwrite the field with the file's value, add `--force-conflicts`. The field manager then becomes the apply of this manifest.

```console
$ kubectl apply --server-side --force-conflicts -f web.yaml
deployment.apps/web serverside-applied
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

With `--server-side`, you can also apply large resources that do not fit in an annotation. The Argo CD installation uses this method, and [Installing Argo CD](../argocd/install.md) explains it.

## `kubectl edit` / `kubectl patch`: change a resource without going through the manifest

You can also rewrite a cluster's resources directly, without going through a file. `kubectl edit` opens the resource in `$EDITOR` and applies the contents you save. Here, to try it without interaction, `sed` is specified in place of an editor.

```console
$ EDITOR="sed -i 's/replicas: 3/replicas: 2/'" kubectl edit deployment web
deployment.apps/web edited
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
2
```

`kubectl patch` takes only the part you want to change, as JSON.

```console
$ kubectl patch deployment web -p '{"spec":{"replicas":3}}'
deployment.apps/web patched
$ kubectl get deployment web -o jsonpath='{.spec.replicas}'
3
```

Neither is reflected in your local manifest. The file and the cluster now disagree, so when you later run `kubectl apply`, the fields written in the file are overwritten with the file's values. To keep a change, fix the file and run `kubectl apply`.

## `kubectl delete -f`: delete the resources in a manifest

If you pass `-f` to `kubectl delete`, it deletes the resources written in the file.

```console
$ kubectl delete -f web.yaml
deployment.apps "web" deleted from default namespace
```
