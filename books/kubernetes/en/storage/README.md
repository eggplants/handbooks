# Storage

When a container is recreated, its file system disappears along with the data written to it. The same happens when a Pod moves to a different node. Put data that you want to keep, and files that you want to share between containers, in a volume. You write a volume in the Pod manifest under `volumes` and tie it to a directory with a container's `volumeMounts`.

Volumes come in kinds with different lifetimes.

| Kind | Content |
|---|---|
| `emptyDir` | Lasts while the Pod is running. Temporary space on the node |
| `configMap`, `secret` | Pass configuration and secret values as files. Explained in [ConfigMaps and Secrets](../config/README.md) |
| `hostPath` | A directory on the node. The Pod can then be placed only on that node and can rewrite the node's files, so do not use it except for special purposes |
| `persistentVolumeClaim` | Lasts independently of the Pod. Uses a PersistentVolume through a storage request |

## `emptyDir`: lasts only as long as the Pod

`emptyDir` creates an empty directory when the Pod is created. You can use it to share files between the containers in a Pod. It survives a container restart, but it is deleted when the Pod is deleted.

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
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:1.29
          volumeMounts:
            - name: scratch
              mountPath: /scratch
      volumes:
        - name: scratch
          emptyDir: {}
```

```console
$ kubectl apply -f web.yaml
deployment.apps/web created
$ kubectl exec deployment/web -- sh -c 'echo "written once" > /scratch/note.txt'
```

Stop the container's process to make the container restart. The Pod is the same, so the `emptyDir` file remains.

```console
$ kubectl exec deployment/web -- nginx -s stop
2026/12/07 01:27:45 [notice] 44#44: signal process started
$ kubectl get pods
NAME                  READY   STATUS    RESTARTS     AGE
web-6ccc99f8c-59gg8   1/1     Running   1 (6s ago)   6s
$ kubectl exec deployment/web -- cat /scratch/note.txt
written once
```

`RESTARTS` became 1, but the file is still there. If you delete the Pod itself, the `emptyDir` is deleted too. The new Pod that the Deployment created does not have the file.

```console
$ kubectl delete pod -l app=web
pod "web-6ccc99f8c-59gg8" deleted from default namespace
$ kubectl exec deployment/web -- cat /scratch/note.txt
cat: /scratch/note.txt: No such file or directory
command terminated with exit code 1
```

## PersistentVolume, PersistentVolumeClaim, and StorageClass

For data that should outlast a Pod, you use three resources.

![A Pod uses a PVC, and a PV is bound to the PVC. A StorageClass creates a PV to match the request](../images/storage-flow.svg)

A PersistentVolume (PV) is a cluster-wide resource that represents the actual storage. A PersistentVolumeClaim (PVC) is a namespaced resource that represents a request: "I want storage of this size". A Pod uses the storage by specifying the PVC's name. A PV that meets its conditions is bound to the PVC. A StorageClass defines how to create PVs automatically. With the k3s defaults, a PV is created when a Pod that uses the PVC is created (`WaitForFirstConsumer`).

k3s has a StorageClass called local-path from the start, which carves PVs out of the node's disk.

```console
$ kubectl get storageclass
NAME                   PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
local-path (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  21m
$ kubectl get persistentvolume
No resources found
```

There is not a single PV yet. The `provisioner` of the StorageClass creates one when a Pod that uses a PVC exists. [PersistentVolumeClaim: use storage that persists](pvc.md) explains how to use it.
