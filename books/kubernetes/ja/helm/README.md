# Helm とはなにか

アプリケーションを Kubernetes で動かすには、Deployment、Service、ConfigMap、Ingress と、何枚ものマニフェストが要る。ほかの人が作ったアプリケーションを使うには、その一式を手に入れて、自分の環境に合わせて、中の値を書き換えることになる。バージョンを上げるときは、差分を調べて、書き換えを繰り返す。

Helm は Kubernetes のパッケージマネージャーである。マニフェストの一式を、チャートというパッケージにまとめ、値を差し込めるテンプレートにして、配布できる。<https://github.com/helm/helm> で開発されていて、Go で書かれ、ライセンスは Apache License 2.0 である。CNCF のプロジェクトである。

![チャートに値を渡して、リリースとして、クラスターに入れる](../images/helm-flow.svg)

Helm の言葉は三つある。

| 言葉 | 意味 |
|---|---|
| チャート | Kubernetes のマニフェストのテンプレートと、既定の値をまとめたパッケージ |
| リリース | チャートを、クラスターに入れたもの。同じチャートを、別の名前で、何度でも入れられる |
| リポジトリ | チャートを置く場所。HTTP のサーバーか、OCI のレジストリ |

`helm install` は、チャートに値を渡して、マニフェストを作り、クラスターに反映して、リリースとして記録する。`helm upgrade` は、リリースを新しいチャートや値で更新し、更新のたびにリビジョンの番号が増える。`helm rollback` は、前のリビジョンに戻す。

リリースの記録は、Helm がリリースを入れた名前空間に、Secret として保存している。k3s が最初から入れている Traefik も、Helm のリリースである。

```console
$ kubectl get secrets --namespace kube-system -l owner=helm
NAME                                    TYPE                 DATA   AGE
sh.helm.release.v1.gateway-api-crd.v1   helm.sh/release.v1   1      27m
sh.helm.release.v1.traefik-crd.v1       helm.sh/release.v1   1      27m
sh.helm.release.v1.traefik.v1           helm.sh/release.v1   1      27m
```

`sh.helm.release.v1.リリース名.v番号` が、リリースのリビジョンごとの記録である。この本では Helm 4.3.2 を使う。

## Helm 3 から変わったこと

Helm 4 は Helm 3 のチャートを、そのまま使える。変わったのは、`helm` コマンドと、内部の仕組みである。

| 変わったところ | 内容 |
|---|---|
| サーバーサイド適用 | 新しいリリースは、既定でサーバーサイド適用で入る。更新とロールバックは、前のリリースと同じ適用の方法を引き継ぐ（`--server-side` で指定できる） |
| `--wait` | 待ち方を選べる。`watcher`（kstatus でリソースの状態を見る）、`hookOnly`、`legacy`。`--wait` を付けないときは `hookOnly`（フックの完了だけを待つ）で、`--wait` だけを付けると `watcher` になる |
| `--atomic` | `--rollback-on-failure` に改名された。`--atomic` は、非推奨の警告つきで、まだ使える |
| `--force` | `--force-replace` に改名された |
| プラグイン | WebAssembly で動く、新しい形式が加わった |
| OCI | `oci://…@sha256:…` の形で、ダイジェストを指定してチャートを入れられる |
