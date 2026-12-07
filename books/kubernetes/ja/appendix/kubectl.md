# `kubectl` コマンド早見表

## コマンド

用途ごとに並べた（`kubectl --help` の分類とは異なる）。括弧内のリンク先の章に、詳しい使い方がある。

| 分類 | コマンド | 内容 |
|---|---|---|
| 基本 | `kubectl run` | Pod を 1 つ作る（[「`kubectl run`: Pod を動かす」](../basics/pod.md)） |
| | `kubectl create` | ファイルや引数から、リソースを作る。`create deployment`、`create job`、`create configmap` など |
| | `kubectl expose` | Deployment や Pod から、Service を作る（[「`kubectl expose`: Service で到達先を固定する」](../basics/service.md)） |
| | `kubectl set` | イメージなど、リソースの一部を変える（`set image`） |
| 調べる | `kubectl get` | リソースの一覧や、1 つを出力する（[「`-o` / `-l` / `--sort-by`: 出力を整える」](../manifest/output.md)） |
| | `kubectl describe` | リソースの詳細と、イベントを出力する |
| | `kubectl explain` | フィールドの定義を表示する（[「`kubectl explain` / `kubectl api-resources`: 書き方を調べる」](../manifest/explain.md)） |
| | `kubectl api-resources` | 使えるリソースの種類を一覧する |
| | `kubectl logs` | コンテナのログを読む |
| | `kubectl events` | イベントを時系列で並べる（[「調べる道具」](../debug/README.md)） |
| | `kubectl top` | ノードと Pod の CPU とメモリの使用量（[「`kubectl autoscale`: 負荷に応じて Pod を増やす」](../scheduling/autoscale.md)） |
| 反映する | `kubectl apply` | マニフェストを反映する（[「`kubectl apply` / `kubectl diff`: 宣言した状態を反映する」](../manifest/apply.md)） |
| | `kubectl diff` | 反映したときの差分を見る |
| | `kubectl delete` | リソースを消す |
| | `kubectl edit` / `kubectl patch` / `kubectl replace` | クラスターのリソースを直接書き換える |
| | `kubectl label` / `kubectl annotate` | ラベルとアノテーションを付ける（[「ラベルとセレクター」](../manifest/labels.md)） |
| | `kubectl kustomize` | Kustomize で、マニフェストを作る（[「Kustomize: ベースとオーバーレイ」](../kustomize/README.md)）。`apply -k` で反映する |
| 更新する | `kubectl rollout` | 更新の状態、履歴、ロールバック（[「`kubectl rollout`: ローリングアップデートとロールバック」](../workloads/rollout.md)） |
| | `kubectl scale` / `kubectl autoscale` | Pod の数を変える。自動で変える |
| ノード | `kubectl cordon` / `kubectl uncordon` / `kubectl drain` | ノードを保守する（[「`kubectl cordon` / `kubectl drain`: ノードを保守する」](../scheduling/drain.md)） |
| | `kubectl taint` | ノードにテイントを付ける |
| デバッグ | `kubectl exec` | コンテナの中でコマンドを実行する（[「`kubectl exec` / `kubectl port-forward`: 動いている Pod に入る」](../debug/exec.md)） |
| | `kubectl port-forward` | 手元のポートを、Pod に転送する |
| | `kubectl cp` | ファイルをコピーする |
| | `kubectl debug` | 調べるためのコンテナを追加する（[「`kubectl debug`: 調べるためのコンテナを追加する」](../debug/debug.md)） |
| | `kubectl proxy` | API サーバーへのプロキシを起動する |
| | `kubectl wait` | 条件を満たすまで待つ |
| 権限 | `kubectl auth can-i` / `kubectl auth whoami` | 権限と、自分を調べる（[「`kubectl auth can-i`: 権限を確かめる」](../rbac/can-i.md)） |
| 設定 | `kubectl config` | kubeconfig を操作する（[「`kubectl config`: kubeconfig とコンテキスト」](../manifest/kubeconfig.md)） |
| | `kubectl kuberc` | `kubectl` の使い勝手の設定 |
| | `kubectl completion` | シェルの補完を出力する |
| そのほか | `kubectl version` / `kubectl cluster-info` | バージョンと、接続先を表示する |

## よく使うオプション

`-n`、`--context`、`--kubeconfig` は、全部のコマンドで使える。ほかのオプションはコマンドによって、使えるものが違う。

| オプション | 内容 |
|---|---|
| `-n`、`--namespace` | 名前空間を指定する |
| `-A`、`--all-namespaces` | すべての名前空間を対象にする（`kubectl get` など） |
| `-f` | マニフェストのファイル、ディレクトリ、URL を指定する |
| `-o` | 出力の形式を指定する（`yaml`、`json`、`wide`、`name`、`jsonpath=…`） |
| `-l`、`--selector` | ラベルで絞る |
| `--context`、`--kubeconfig` | 接続先を、コマンドごとに切り替える |
| `--dry-run=client`、`--dry-run=server` | 実際には変更せずに、結果を確かめる |
| `-w`、`--watch` | 変化を見続ける（`kubectl get`） |

## リソースの短縮名

`kubectl api-resources` の `SHORTNAMES` に出る、よく使う短縮名である。

| 短縮名 | リソース |
|---|---|
| `po` | pods |
| `deploy` | deployments |
| `rs` | replicasets |
| `ds` | daemonsets |
| `sts` | statefulsets |
| `cj` | cronjobs |
| `svc` | services |
| `ing` | ingresses |
| `netpol` | networkpolicies |
| `cm` | configmaps |
| `pvc` | persistentvolumeclaims |
| `pv` | persistentvolumes |
| `sc` | storageclasses |
| `sa` | serviceaccounts |
| `hpa` | horizontalpodautoscalers |
| `pdb` | poddisruptionbudgets |
| `ns` | namespaces |
| `no` | nodes |
| `ep` | endpoints |
| `ev` | events |
| `crd` | customresourcedefinitions |
