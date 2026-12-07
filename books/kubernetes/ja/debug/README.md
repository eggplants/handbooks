# 調べる道具

Pod が動かない。応答が遅い。ログに謎のエラーが出ている。原因を探すときに、いきなりコンテナの中に入る必要はない。状態、イベント、ログを先に見ると、原因が見つかることが多い。

| 知りたいこと | 使うもの |
|---|---|
| リソースの状態と、起きた出来事 | `kubectl get`、`kubectl describe`、`kubectl events` |
| アプリケーションの出力 | `kubectl logs` |
| コンテナの中の様子 | `kubectl exec`、`kubectl cp` |
| 手元から Pod に接続する | `kubectl port-forward` |
| 手元から API サーバーを呼ぶ | `kubectl proxy` |
| シェルのないコンテナを調べる | `kubectl debug` |

`get`、`describe`、`events`、`logs` は、リソースを変えない。まず、そこから調べる。`kubectl get` と `kubectl describe` は[「`kubectl get` / `kubectl describe` / `kubectl logs`: 状態を調べる」](../basics/inspect.md)で説明した。

## `kubectl events`: 起きた出来事を時系列で見る

イベントはリソースに起きた出来事の記録で、Pod が起動しない理由や、スケジューラーが Pod を置けなかった理由が、ここに残る。イベントは既定では 1 時間たつと消える。`kubectl events` は、名前空間のイベントを時刻順に並べる。`--types=Warning` で、警告だけに絞れる。存在しないイメージの Pod を作って、警告を出してみる。

```console
$ kubectl run broken --image=nginx:no-such-tag
pod/broken created
$ kubectl events --types=Warning
LAST SEEN   TYPE      REASON   OBJECT       MESSAGE
7s          Warning   Failed   Pod/broken   Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
7s          Warning   Failed   Pod/broken   Error: ErrImagePull
7s          Warning   Failed   Pod/broken   Error: ImagePullBackOff
```

`--for` を付けると、特定のリソースのイベントだけが出る。

```console
$ kubectl events --for pod/broken
LAST SEEN   TYPE      REASON      OBJECT       MESSAGE
8s          Normal    Pulling     Pod/broken   Pulling image "nginx:no-such-tag"
8s          Normal    Scheduled   Pod/broken   Successfully assigned default/broken to node1
7s          Warning   Failed      Pod/broken   Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
7s          Warning   Failed      Pod/broken   Error: ErrImagePull
7s          Normal    BackOff     Pod/broken   Back-off pulling image "nginx:no-such-tag"
7s          Warning   Failed      Pod/broken   Error: ImagePullBackOff
```

`-w`（`--watch`）で、新しいイベントを見続けられる。

## `kubectl logs` の使い分け

`kubectl logs` は、Pod の名前のほかに、いくつかの指定ができる。

| 指定 | 内容 |
|---|---|
| `-c コンテナ名` | Pod の中のコンテナを選ぶ。`--all-containers` で、すべて |
| `-p`（`--previous`） | 再起動する前のコンテナのログ。クラッシュの原因を調べるときに使う |
| `-f` | 新しい出力を見続ける |
| `--since=10m` / `--tail=20` | 期間や行数で絞る |
| `--timestamps` | 各行に時刻を付ける |
| `-l ラベル` | ラベルに合うすべての Pod のログをまとめる。`--prefix` で、行ごとに Pod の名前を付ける |
| `deploy/名前` | Deployment の Pod のどれか 1 つ |

複数の Pod のログを、ラベルでまとめて読む。

```console
$ kubectl create deployment web --image=nginx:1.29 --replicas=2
deployment.apps/web created
$ kubectl logs -l app=web --prefix --tail=1
[pod/web-689b9bdbdd-m2n4n/nginx] 2026/12/07 01:29:54 [notice] 1#1: start worker process 36
[pod/web-689b9bdbdd-rl6dc/nginx] 2026/12/07 01:29:54 [notice] 1#1: start worker process 36
```

`kubectl logs` が読めるのは、ノードに残っているログである。Pod が消えると、そのログも消える。長く残すには、ログを集めて、クラスターの外に送る仕組みが要る。
