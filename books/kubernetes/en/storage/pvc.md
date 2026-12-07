# PersistentVolumeClaim: use storage that persists

A database's data must survive even when its Pod is recreated. When you request storage with a PersistentVolumeClaim (PVC) and create a Pod that uses that PVC, the StorageClass creates a PersistentVolume (PV) and binds it to the PVC.

## Creating a PVC

Create a PVC that requests 1 GiB of storage.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
```

| Key | Meaning |
|---|---|
| `accessModes` | How the volume is used. `ReadWriteOnce` allows read and write from one node. `ReadOnlyMany` allows read-only access from many nodes. `ReadWriteMany` allows read and write from many nodes. `ReadWriteOncePod` allows read and write from only one Pod |
| `resources.requests.storage` | The size requested |
| `storageClassName` | The name of the StorageClass. If omitted, the default StorageClass is used |

The `accessModes` value that local-path supports is `ReadWriteOnce`.

```console
$ kubectl apply -f data-pvc.yaml
persistentvolumeclaim/data created
$ kubectl get pvc data
NAME   STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
data   Pending                                      local-path     <unset>                 0s
```

The PVC stays `Pending`. The `VOLUMEBINDINGMODE` of the local-path StorageClass is `WaitForFirstConsumer`, and it does not create a PV until a Pod that uses the PVC is created. This is so that it creates the storage on the node where the Pod is placed.

```console
$ kubectl describe pvc data | sed -n '/^Events:/,$p'
Events:
  Type    Reason                Age   From                         Message
  ----    ------                ----  ----                         -------
  Normal  WaitForFirstConsumer  0s    persistentvolume-controller  waiting for first consumer to be created before binding
```

## Using a PVC from a Pod

Write the PVC's name in the Pod's `volumes` and mount it in the container.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: writer
spec:
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "echo hello > /data/hello.txt; sleep 3600"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: data
```

```console
$ kubectl apply -f writer.yaml
pod/writer created
$ kubectl get pvc,pv
NAME                         STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
persistentvolumeclaim/data   Bound    pvc-1f86fdd5-180b-40fa-8c71-e413e5723b89   1Gi        RWO            local-path     <unset>                 5s

NAME                                                        CAPACITY   ACCESS MODES   RECLAIM POLICY   STATUS   CLAIM          STORAGECLASS   VOLUMEATTRIBUTESCLASS   REASON   AGE
persistentvolume/pvc-1f86fdd5-180b-40fa-8c71-e413e5723b89   1Gi        RWO            Delete           Bound    default/data   local-path     <unset>                          1s
```

When the Pod was created, a PV was created, and the PVC became `Bound`. The PV's name is `pvc-` followed by a random string. `Delete` under `RECLAIM POLICY` means that if you delete the PVC, the PV and the data in it are deleted too.

## The data remains even if the Pod disappears

Delete the Pod and create a different Pod that uses the same PVC.

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: reader
spec:
  containers:
    - name: app
      image: busybox:1.37
      args: [sleep, "3600"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: data
```

```console
$ kubectl delete pod writer
pod "writer" deleted from default namespace
$ kubectl apply -f reader.yaml
pod/reader created
$ kubectl exec reader -- cat /data/hello.txt
hello
```

The file that `writer` wrote could be read from `reader`.

## A local-path volume is tied to a node

A PV that local-path creates lives on the disk of one node. So a Pod that uses this PV can be placed only on that node. You can check this in the PV's `Node Affinity`.

```console
$ kubectl describe pv pvc-1f86fdd5-180b-40fa-8c71-e413e5723b89 | grep -A2 'Node Affinity'
Node Affinity:
  Required Terms:
    Term 0:        kubernetes.io/hostname in [node1]
```

By default in k3s, the data is placed on the node under `/var/lib/rancher/k3s/storage`, in a directory for each PV. If the node breaks, the data is lost too. If you need data that spans several nodes, or want to protect data against a node failure, install a different storage mechanism.

## Deleting a PVC

When you delete a PVC, the PV is deleted too, according to the `Delete` reclaim policy. While a Pod is using the PVC, its deletion is held pending. Delete the Pod first.

```console
$ kubectl delete pod reader
pod "reader" deleted from default namespace
$ kubectl delete pvc data
persistentvolumeclaim "data" deleted from default namespace
$ kubectl get pv
No resources found
```

The PV was deleted along with the PVC. The data is lost too. For data you do not want deleted, set the StorageClass's `reclaimPolicy` to `Retain`, or, after the PV has been created, change the PV's `persistentVolumeReclaimPolicy` to `Retain` with `kubectl patch pv`. The PV and the data in it remain, and you decide by hand what to do with them.
