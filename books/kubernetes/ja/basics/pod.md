# `kubectl run`: Pod を動かす

`kubectl run` は、イメージを指定して Pod を 1 つ作る。`docker run` に近い使い方をするコマンドである。

## Pod を一つ動かす

nginx のイメージで、`web` という名前の Pod を作る。

```console
$ kubectl run web --image=nginx:1.29
pod/web created
```

作った直後は、イメージを取得してコンテナを起動する途中なので、`STATUS` が `ContainerCreating` のことがある。`Running` になるまで少し待つ。

```console
$ kubectl get pod web
NAME   READY   STATUS    RESTARTS   AGE
web    1/1     Running   0          0s
```

`READY` の `1/1` は Pod の中のコンテナ 1 つのうち、1 つが準備できているという意味である。IP アドレスやノードを見るには `-o wide` を付ける。

```console
$ kubectl get pod web -o wide
NAME   READY   STATUS    RESTARTS   AGE   IP           NODE    NOMINATED NODE   READINESS GATES
web    1/1     Running   0          0s    10.42.0.15   node1   <none>           <none>
```

この IP アドレスはクラスターの中でだけ届く。クラスターの外から届かせる方法は、[「NodePort と LoadBalancer」](../network/exposure.md)と[「Ingress: HTTP で外に公開する」](../network/ingress.md)で説明する。

## `--rm` / `-i`: 使い捨ての Pod でコマンドを実行する

調べものをするときには、Pod を作ってコマンドを一つ動かし、終わったら消したい。`--rm` を付けると、コンテナが終了したときに Pod を削除する。`-i` で標準入力を接続し、`--restart=Never` で、終了したコンテナを Kubernetes が再起動しないようにする。`--` から後ろはコンテナで動かすコマンドである。

```console
$ kubectl run tmp --rm -i --restart=Never --image=busybox:1.37 -- sh -c 'sleep 2; echo hello'
All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
hello
pod "tmp" deleted from default namespace
```

最初の 2 行は、`-i` を付けたときに `kubectl` が出す案内である。`hello` が、コンテナの出力である。最後の `pod "tmp" deleted` は、`--rm` が Pod を削除したことを表す。`echo hello` だけのようにすぐ終わるコマンドでは、`kubectl` がコンテナに接続するより先にコンテナが終わってしまい、警告が出たり、出力が重複したりすることがある。そのため、ここでは `sleep 2` を挟んでいる。シェルに入る使い方（`kubectl run -it --rm ... -- sh`）は[「`kubectl exec` / `kubectl port-forward`: 動いている Pod に入る」](../debug/exec.md)で扱う。

## `--env` / `--port` / `--labels`: 設定を付ける

環境変数は `--env`、コンテナが待ち受けるポートは `--port`、ラベルは `--labels` で付ける。実際に作る前に、どんな Pod になるかを、`--dry-run=client -o yaml` で YAML として見られる。`--dry-run=client` は、クラスターには何も作らず、`kubectl` の中で組み立てた結果を出力する。

```console
$ kubectl run web2 --image=nginx:1.29 --port=80 --env=LANG=ja_JP.UTF-8 --labels=app=web \
  --dry-run=client -o yaml
apiVersion: v1
kind: Pod
metadata:
  labels:
    app: web
  name: web2
spec:
  containers:
  - env:
    - name: LANG
      value: ja_JP.UTF-8
    image: nginx:1.29
    name: web2
    ports:
    - containerPort: 80
    resources: {}
  dnsPolicy: ClusterFirst
  restartPolicy: Always
status: {}
```

出力された YAML はそのまま Pod のマニフェストである。`--port` は、コンテナが待ち受けるポートを `containerPort` に記録するだけで、ポートを開けたり、外に公開したりはしない。マニフェストの読み方は[「マニフェストで状態を宣言する」](../manifest/README.md)の章で説明する。

## 直接作った Pod は、消えると戻らない

Pod を消してみる。

```console
$ kubectl delete pod web
pod "web" deleted from default namespace
$ kubectl get pods
No resources found in default namespace.
```

最初に作った `web` は消えたままで、別の Pod が代わりに作られることもない。`kubectl run` で作った Pod には、数を保つ仕組みが付いていないためである。Pod が消えたときに作り直してほしいときは、次の[「`kubectl create deployment` / `kubectl scale`: Pod の数を保つ」](deployment.md)のように、Deployment を通して作る。
