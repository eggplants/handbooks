# PersistentVolumeClaim: 消えないストレージを使う

データベースのデータは、Pod が作り直されても、残っていなければならない。PersistentVolumeClaim（PVC）で、ストレージを要求し、その PVC を使う Pod を作ると、StorageClass が PersistentVolume（PV）を作って、PVC に結び付ける。

## PVC を作る

1 GiB のストレージを要求する PVC を作る。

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

| キー | 意味 |
|---|---|
| `accessModes` | ボリュームの使い方。`ReadWriteOnce` は、1 つのノードから読み書きできる。`ReadOnlyMany` は、複数のノードから読み取りだけ。`ReadWriteMany` は、複数のノードから読み書きできる。`ReadWriteOncePod` は、1 つの Pod だけから読み書きできる |
| `resources.requests.storage` | 要求する大きさ |
| `storageClassName` | StorageClass の名前。省略すると、既定の StorageClass が使われる |

local-path が対応する `accessModes` は、`ReadWriteOnce` である。

```console
$ kubectl apply -f data-pvc.yaml
persistentvolumeclaim/data created
$ kubectl get pvc data
NAME   STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   VOLUMEATTRIBUTESCLASS   AGE
data   Pending                                      local-path     <unset>                 0s
```

PVC は `Pending` のままである。local-path の StorageClass は、`VOLUMEBINDINGMODE` が `WaitForFirstConsumer` で、PVC を使う Pod が作られるまで、PV を作らない。ストレージを、Pod が置かれるノードに作るためである。

```console
$ kubectl describe pvc data | sed -n '/^Events:/,$p'
Events:
  Type    Reason                Age   From                         Message
  ----    ------                ----  ----                         -------
  Normal  WaitForFirstConsumer  0s    persistentvolume-controller  waiting for first consumer to be created before binding
```

## Pod から PVC を使う

Pod の `volumes` に PVC の名前を書いて、コンテナにマウントする。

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

Pod が作られると、PV が作られて、PVC は `Bound` になった。PV の名前は `pvc-` に、ランダムな文字列が付く。`RECLAIM POLICY` の `Delete` は PVC を消すと、PV と中のデータも消えるという意味である。

## Pod が消えても、データは残る

Pod を消して、同じ PVC を使う別の Pod を作る。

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

`writer` が書いたファイルが `reader` から読めた。

## local-path のボリュームは、ノードに結び付く

local-path が作る PV は、1 つのノードのディスク上にある。そのため、この PV を使う Pod はそのノードにしか置けない。PV の `Node Affinity` で確かめられる。

```console
$ kubectl describe pv pvc-1f86fdd5-180b-40fa-8c71-e413e5723b89 | grep -A2 'Node Affinity'
Node Affinity:
  Required Terms:
    Term 0:        kubernetes.io/hostname in [node1]
```

データは k3s の既定ではノードの `/var/lib/rancher/k3s/storage` の下に、PV ごとのディレクトリとして置かれる。ノードが壊れると、データも失われる。複数のノードにまたがるデータが要る、あるいはノードの障害からデータを守りたいなら、別のストレージの仕組みを入れる。

## PVC を消す

PVC を消すと、`Delete` の再利用ポリシーによって、PV も消える。Pod が使っているあいだは、PVC は削除が保留される。先に Pod を消す。

```console
$ kubectl delete pod reader
pod "reader" deleted from default namespace
$ kubectl delete pvc data
persistentvolumeclaim "data" deleted from default namespace
$ kubectl get pv
No resources found
```

PV は PVC と一緒に消えた。データも失われている。消したくないデータには StorageClass の `reclaimPolicy` を `Retain` にするか、PV ができたあとに `kubectl patch pv` で、PV の `persistentVolumeReclaimPolicy` を `Retain` に変える。PV と中のデータが残り、手動で扱いを決める。
