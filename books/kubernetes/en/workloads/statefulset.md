# StatefulSet: keep names and storage stable

A Deployment's Pod gets a new name and IP address every time it is recreated. Unless you use a PersistentVolumeClaim, the contents of its storage are lost along with the Pod. That is inconvenient for an application such as a database, which needs to tell which Pod has which role or to keep the same data. A StatefulSet gives Pods fixed names and, even when a Pod is recreated, hands it the same name and the same storage.

## Creating a StatefulSet

A StatefulSet names its Pods in the form `StatefulSet name-number`. It creates Pods in order from the smallest number, waiting for each one to be ready before it creates the next. To give each Pod a fixed DNS name, you combine it with a Service that has `clusterIP: None` (a headless Service).

```yaml
apiVersion: v1
kind: Service
metadata:
  name: web
spec:
  clusterIP: None
  selector:
    app: web
  ports:
    - port: 80
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: web
spec:
  serviceName: web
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
          volumeMounts:
            - name: www
              mountPath: /usr/share/nginx/html
  volumeClaimTemplates:
    - metadata:
        name: www
      spec:
        accessModes: [ReadWriteOnce]
        resources:
          requests:
            storage: 100Mi
```

`serviceName` is the name of the headless Service that manages the Pods' DNS names. `volumeClaimTemplates` is a template for creating a storage request (a PersistentVolumeClaim) for each Pod. The [Storage](../storage/README.md) chapter explains storage.

If you run `kubectl get pods -w` in another terminal while you apply the manifest, you can watch the Pods being created in the order `web-0`, `web-1`.

```console
$ kubectl get pods -l app=web -w
NAME    READY   STATUS    RESTARTS   AGE
web-0   0/1     Pending   0          0s
web-0   0/1     Pending   0          0s
web-0   0/1     Pending   0          7s
web-0   0/1     ContainerCreating   0          7s
web-0   0/1     ContainerCreating   0          8s
web-0   1/1     Running             0          8s
web-1   0/1     Pending             0          0s
web-1   0/1     Pending             0          0s
web-1   0/1     Pending             0          4s
web-1   0/1     ContainerCreating   0          4s
web-1   0/1     ContainerCreating   0          4s
web-1   1/1     Running             0          4s
```

`web-1` is not created until `web-0` is `Running`.

```console
$ kubectl get pods -l app=web
NAME    READY   STATUS    RESTARTS   AGE
web-0   1/1     Running   0          14s
web-1   1/1     Running   0          6s
$ kubectl get pvc
NAME        STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
www-web-0   Bound    pvc-74b089ea-9212-44f3-97f2-2d522251c25f   100Mi      RWO            local-path     <unset>                 14s
www-web-1   Bound    pvc-ec4a1e51-1f2e-46da-8c05-b3723cb36438   100Mi      RWO            local-path     <unset>                 6s
```

The PersistentVolumeClaims were created in the form `template name-Pod name`: `www-web-0` and `www-web-1`.

## Deleting a Pod brings back its name and data

Write a file to the storage of `web-0`.

```console
$ kubectl exec web-0 -- sh -c 'echo "I am web-0" > /usr/share/nginx/html/index.html'
$ kubectl delete pod web-0
pod "web-0" deleted from default namespace
$ kubectl get pods -l app=web
NAME    READY   STATUS    RESTARTS   AGE
web-0   1/1     Running   0          1s
web-1   1/1     Running   0          8s
$ kubectl exec web-0 -- cat /usr/share/nginx/html/index.html
I am web-0
```

The Pod was recreated, and its name is still `web-0`. The same PersistentVolumeClaim was attached again, so the file you wrote is still there.

A headless Service creates a DNS name for each Pod. You can call a specific Pod in the form `Pod name.Service name`. To check this, run a Pod that has `curl` installed and call from inside it.

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -s http://web-0.web
I am web-0
```

## PersistentVolumeClaims after you delete a StatefulSet

By default, deleting a StatefulSet does not delete its PersistentVolumeClaims (you can change this with `persistentVolumeClaimRetentionPolicy`). This is so that you do not lose data by mistake. When you no longer need them, delete the PersistentVolumeClaims separately.

```console
$ kubectl delete statefulset web
statefulset.apps "web" deleted from default namespace
$ kubectl get pvc
NAME        STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
www-web-0   Bound    pvc-74b089ea-9212-44f3-97f2-2d522251c25f   100Mi      RWO            local-path     <unset>                 17s
www-web-1   Bound    pvc-ec4a1e51-1f2e-46da-8c05-b3723cb36438   100Mi      RWO            local-path     <unset>                 9s
$ kubectl delete pvc www-web-0 www-web-1
persistentvolumeclaim "www-web-0" deleted from default namespace
persistentvolumeclaim "www-web-1" deleted from default namespace
$ kubectl delete service web
service "web" deleted from default namespace
```

Scaling down works the same way. Even if you reduce the number of Pods, the PersistentVolumeClaims remain. If you later raise the number of Pods again, the PersistentVolumeClaims that remained are attached again to the Pods with the same numbers.
