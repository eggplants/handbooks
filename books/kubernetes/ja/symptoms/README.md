# 症状から探す

`kubectl get pods` の `STATUS` と `READY` の列から、Pod が起動する前なのか、起動したあとに落ちているのか、動いているのに届かないのかが分かる。どの段階かが分かれば、最初に見る場所が決まる。

![Pod の症状ごとに、最初に見る場所を決める](../images/symptoms-flow.svg)

| 症状 | よくある原因 | 最初に見るもの |
|---|---|---|
| `Pending` | 置けるノードがない。要求したボリュームがない | `kubectl describe pod` の `Events` |
| `ContainerCreating` のまま進まない | ConfigMap や Secret がない。ボリュームをマウントできない | `kubectl describe pod` の `Events` |
| `ImagePullBackOff`、`ErrImagePull` | イメージの名前やタグの間違い。レジストリの認証 | `kubectl describe pod` の `Events` |
| `CrashLoopBackOff` | コンテナが起動してすぐ終了する | `kubectl logs --previous` |
| `OOMKilled` | メモリの上限を超えた | `kubectl describe pod` の `Last State` と、`kubectl logs --previous` |
| `Running` だが `READY` が `0/1` | `readinessProbe` が失敗している | `kubectl describe pod` の `Events` と、`kubectl describe service` の `Endpoints` |
| `Running` で `READY` も `1/1`、でも届かない | Service のセレクターやポートの間違い | `kubectl describe service` の `Endpoints`、`kubectl get endpointslices` |

起動するまでの症状（`Pending`、`ContainerCreating`、`ImagePullBackOff`）は、`kubectl describe pod` の `Events` に原因が書いてあることが多い。起動したあとに落ちる症状は、`Events` ではなく、終了コードとログから読む。

次の三つのページで、`Pending` と `ContainerCreating`、`ImagePullBackOff` と `CrashLoopBackOff`、届かない Service を、実際に起こしてから、原因をたどる。`OOMKilled` は[「`resources`: CPU とメモリを割り当てる」](../workloads/resources.md)で、`READY` が `0/1` になる症状は[「`startupProbe` / `readinessProbe` / `livenessProbe`: 起動と準備の完了を伝える」](../workloads/probes.md)で起こしている。
