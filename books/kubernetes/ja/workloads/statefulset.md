# StatefulSet: 名前とストレージを保つ

Deployment の Pod は作り直されるたびに、名前も IP アドレスも変わる。PersistentVolumeClaim を使わなければ、ストレージの中身も Pod と一緒に失われる。データベースのように、どの Pod がどの役割かを区別したり、同じデータを持ち続けたりしたいアプリケーションには、これでは都合が悪い。StatefulSet は Pod に決まった名前を付け、Pod が作り直されても、同じ名前と同じストレージを渡す。

## StatefulSet を作る

StatefulSet は Pod の名前を、`StatefulSet の名前-番号` の形にする。Pod は番号の小さい順に、1 つ作って準備ができてから、次を作る。Pod に決まった DNS 名を与えるために、`clusterIP: None` の Service（ヘッドレス Service）と組み合わせる。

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

`serviceName` は、Pod の DNS 名を管理するヘッドレス Service の名前である。`volumeClaimTemplates` は、Pod ごとに、ストレージの要求（PersistentVolumeClaim）を作るひな形である。ストレージは[「ストレージ」](../storage/README.md)の章で説明する。

別の端末で `kubectl get pods -w` を実行しながら、マニフェストを反映すると、Pod が `web-0`、`web-1` の順に作られる様子が見える。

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

`web-0` が `Running` になるまで、`web-1` は作られない。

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

PersistentVolumeClaim は、`ひな形の名前-Pod の名前` の形で、`www-web-0` と `www-web-1` が作られた。

## Pod を消しても、名前とデータは戻る

`web-0` の保存先に、ファイルを書き込む。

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

Pod は作り直され、名前も `web-0` のままである。同じ PersistentVolumeClaim が付け直されたので、書き込んだファイルが残っている。

ヘッドレス Service は Pod ごとの DNS 名を作る。`Pod の名前.Service の名前` の形で、特定の Pod を呼べる。確かめるために、`curl` を入れた Pod を動かしておいて、その中から呼ぶ。

```console
$ kubectl run client --image=curlimages/curl -- sleep 3600
pod/client created
$ kubectl exec client -- curl -s http://web-0.web
I am web-0
```

## StatefulSet を消したあとの PersistentVolumeClaim

既定では StatefulSet を消しても、PersistentVolumeClaim は消えない（`persistentVolumeClaimRetentionPolicy` で変えられる）。データを誤って失わないためである。不要になったら、PersistentVolumeClaim を別に消す。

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

スケールダウンも同じで、Pod の数を減らしても、PersistentVolumeClaim は残る。あとで Pod の数を戻すと、残っていた PersistentVolumeClaim が、同じ番号の Pod に付け直される。
