# `ImagePullBackOff` と `CrashLoopBackOff`

どちらも「失敗して、待ってから、再び試す」を繰り返している状態を表す。待ち時間は、失敗が続くたびに延びていく。`ImagePullBackOff` は、イメージを取得できないことを、`CrashLoopBackOff` は、コンテナが起動して、すぐに終了することを表す。

## `ImagePullBackOff`: イメージを取得できない

存在しないタグのイメージで、Pod を作る。

```console
$ kubectl run broken --image=nginx:no-such-tag
pod/broken created
$ kubectl get pod broken
NAME     READY   STATUS         RESTARTS   AGE
broken   0/1     ErrImagePull   0          11s
$ kubectl describe pod broken | sed -n '/^Events:/,$p'
Events:
  Type     Reason     Age   From               Message
  ----     ------     ----  ----               -------
  Normal   Scheduled  10s   default-scheduler  Successfully assigned default/broken to node1
  Normal   Pulling    10s   kubelet            spec.containers{broken}: Pulling image "nginx:no-such-tag"
  Warning  Failed     9s    kubelet            spec.containers{broken}: Failed to pull image "nginx:no-such-tag": rpc error: code = NotFound desc = failed to pull and unpack image "docker.io/library/nginx:no-such-tag": failed to resolve reference "docker.io/library/nginx:no-such-tag": docker.io/library/nginx:no-such-tag: not found
  Warning  Failed     9s    kubelet            spec.containers{broken}: Error: ErrImagePull
  Normal   BackOff    8s    kubelet            spec.containers{broken}: Back-off pulling image "nginx:no-such-tag"
  Warning  Failed     8s    kubelet            spec.containers{broken}: Error: ImagePullBackOff
```

最初は `ErrImagePull`（取得に失敗した）、続いて `ImagePullBackOff`（待ってから、再試行する）になる。`Events` の `Failed to pull image` の行に、レジストリが返したエラーが書かれている。この例の `not found` は、タグが存在しないことを表す。

イメージを取得できない原因は、次のとおりである。

| エラーの内容 | 原因 | 対処 |
|---|---|---|
| `not found` | イメージの名前やタグの誤り | 名前とタグを、レジストリで確かめる |
| `unauthorized`、`pull access denied` | プライベートなレジストリの認証がない | `imagePullSecrets` に、認証情報の Secret を指定する（[「Secret: 秘密の値を渡す」](../config/secret.md)） |
| `no such host`、`i/o timeout` | ノードからレジストリに届かない | ノードの DNS、ネットワーク、プロキシ |
| `toomanyrequests` | レジストリの取得回数の制限 | 認証して取得する。ミラーを使う |

## `CrashLoopBackOff`: コンテナが起動してすぐ終わる

起動した直後に、エラーを出して終了するコンテナを動かす。

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: crash
spec:
  containers:
    - name: app
      image: busybox:1.37
      args: [sh, -c, "echo starting; echo 'fatal: cannot open /etc/app.conf' >&2; exit 1"]
```

```console
$ kubectl apply -f crash.yaml
pod/crash created
$ kubectl get pod crash
NAME    READY   STATUS             RESTARTS      AGE
crash   0/1     CrashLoopBackOff   4 (70s ago)   2m41s
```

`RESTARTS` が増えていて、`STATUS` が `CrashLoopBackOff` である。再起動の直後は `Error` と表示されることがあり、再起動までの待ち時間が延びたところで、`CrashLoopBackOff` に変わる。コンテナは、起動して終了するたびに、kubelet に再起動されるが、再起動までの待ち時間は、10 秒、20 秒、40 秒と延びて、最大で 5 分になる。コンテナが 10 分続けて動くと、待ち時間はもとに戻る。

コンテナが終了した理由は、イベントではなく、ログと、終了コードにある。`kubectl logs` に `--previous`（`-p`）を付けると、直前に終了したコンテナの出力が読める。コンテナが再起動を待っているあいだ（`CrashLoopBackOff` と表示されるときなど）に使う。

```console
$ kubectl logs crash --previous
starting
fatal: cannot open /etc/app.conf
```

エラーメッセージから、設定ファイルを開けないことが分かる。終了コードは `kubectl describe` の `Last State` にある。

```console
$ kubectl describe pod crash | grep -A6 'Last State'
    Last State:     Terminated
      Reason:       Error
      Exit Code:    1
      Started:      Mon, 07 Dec 2026 11:00:04 +0900
      Finished:     Mon, 07 Dec 2026 11:00:04 +0900
    Ready:          False
    Restart Count:  4
```

終了コードの目安は次のとおりである。

| 終了コード | 意味 |
|---|---|
| 0 | 正常に終了した（Pod の `restartPolicy` が `Always` だと、再起動される） |
| 1 | アプリケーションのエラー |
| 126、127 | シェルが報告する、コマンドを実行できない、見つからない |
| 128 | コンテナを起動できなかった（`StartError`。コマンドが見つからないときなど） |
| 137 | シグナル 9（`SIGKILL`）で終了した。メモリの上限を超えたときの値でもある（[「`resources`: CPU とメモリを割り当てる」](../workloads/resources.md)） |
| 143 | シグナル 15（`SIGTERM`）で終了した。Pod を止めるときの、通常の終わり方 |

コンテナの中のコマンドが見つからないときも、起動できずに終了する。

```console
$ kubectl run nocmd --image=busybox:1.37 --restart=Never --command -- no-such-command
pod/nocmd created
$ kubectl get pod nocmd
NAME    READY   STATUS       RESTARTS   AGE
nocmd   0/1     StartError   0          6s
$ kubectl describe pod nocmd | grep -E 'Reason:|Message:|Exit Code'
      Reason:       StartError
      Message:      failed to create containerd task: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "no-such-command": executable file not found in $PATH
      Exit Code:    128
```

この例は `--restart=Never` なので、再起動は繰り返されず、`CrashLoopBackOff` にはならない。`restartPolicy` が `Always` なら、`CrashLoopBackOff` になる。

起動しないコンテナを調べるときは、`kubectl debug --copy-to` で、コマンドを `sleep` に入れ替えた複製を作ると、中に入って、手でコマンドを実行できる（[「`kubectl debug`: 調べるためのコンテナを追加する」](../debug/debug.md)）。
