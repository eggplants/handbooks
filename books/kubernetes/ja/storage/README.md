# ストレージ

コンテナのファイルシステムは、コンテナが作り直されると、書いたデータごと消える。Pod が別のノードに移ったときも同じである。残したいデータや、コンテナ同士で共有したいファイルは、ボリュームに置く。ボリュームは Pod のマニフェストに `volumes` として書き、コンテナの `volumeMounts` でディレクトリに結び付ける。

ボリュームには、寿命の違う種類がある。

| 種類 | 内容 |
|---|---|
| `emptyDir` | Pod が動いているあいだ。ノードの一時的な領域 |
| `configMap`、`secret` | 設定と秘密の値をファイルとして渡す。[「ConfigMap と Secret」](../config/README.md)で説明した |
| `hostPath` | ノードのディレクトリ。Pod は、そのノードにしか置けなくなり、ノードのファイルを書き換えられるので、特別な用途以外には使わない |
| `persistentVolumeClaim` | Pod の寿命とは別。ストレージの要求を通して、PersistentVolume を使う |

## `emptyDir`: Pod の寿命のあいだだけ残る

`emptyDir` は、Pod を作るときに空のディレクトリを作る。Pod の中のコンテナ同士で、ファイルを共有するのに使える。コンテナが再起動しても残るが、Pod が消えると、消える。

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

コンテナのプロセスを止めて、コンテナを再起動させる。Pod は同じなので、`emptyDir` のファイルは残る。

```console
$ kubectl exec deployment/web -- nginx -s stop
2026/12/07 01:27:45 [notice] 44#44: signal process started
$ kubectl get pods
NAME                  READY   STATUS    RESTARTS     AGE
web-6ccc99f8c-59gg8   1/1     Running   1 (6s ago)   6s
$ kubectl exec deployment/web -- cat /scratch/note.txt
written once
```

`RESTARTS` が 1 になったが、ファイルは残っている。Pod そのものを消すと、`emptyDir` も消える。Deployment が作り直した新しい Pod には、ファイルがない。

```console
$ kubectl delete pod -l app=web
pod "web-6ccc99f8c-59gg8" deleted from default namespace
$ kubectl exec deployment/web -- cat /scratch/note.txt
cat: /scratch/note.txt: No such file or directory
command terminated with exit code 1
```

## PersistentVolume と PersistentVolumeClaim と StorageClass

Pod の寿命より長く残したいデータには、三つのリソースを使う。

![Pod が PVC を使い、PVC に PV が結び付く。StorageClass は、要求に合わせて PV を作る](../images/storage-flow.svg)

PersistentVolume（PV）は、ストレージの実体を表す、クラスター全体のリソースである。PersistentVolumeClaim（PVC）は、「これだけの大きさのストレージがほしい」という要求を表す、名前空間のリソースである。Pod は PVC の名前を指定してストレージを使う。PVC には、条件に合う PV が結び付く。StorageClass は PV を自動で作る方法を決める。k3s の既定では、PVC を使う Pod が作られたときに、PV が作られる（`WaitForFirstConsumer`）。

k3s には、local-path という StorageClass が最初からあり、ノードのディスクを、PV として切り出す。

```console
$ kubectl get storageclass
NAME                   PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
local-path (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  21m
$ kubectl get persistentvolume
No resources found
```

PV はまだ 1 つもない。PVC を使う Pod ができたときに、StorageClass の `provisioner` が作る。使い方は[「PersistentVolumeClaim: 消えないストレージを使う」](pvc.md)で説明する。
