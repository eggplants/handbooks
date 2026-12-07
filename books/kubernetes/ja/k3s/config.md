# `config.yaml`: 起動オプションを設定ファイルに置く

k3s の動作は起動のオプションで変える。インストールスクリプトに環境変数や引数を渡す方法は、スクリプトを再実行したときに、前回の値が失われる。オプションの一覧を、ファイルに書いておけば、k3s を入れた方法に関係なく、同じ設定を再現できる。

## 設定ファイルを書く

k3s は起動するとき、`/etc/rancher/k3s/config.yaml` を読む。ファイルのキーはオプションの名前から、先頭の `--` を取ったものである。何度も指定できるオプション（`--node-label` など）は、YAML のリストで書く。真偽値のオプションは `true` か `false` で書く。

```yaml
# /etc/rancher/k3s/config.yaml
node-label:
  - role=demo
write-kubeconfig-mode: "0644"
```

次のコマンドラインと、同じ意味になる。

```console
$ k3s server --node-label role=demo --write-kubeconfig-mode 0644
```

ファイルを置いて、k3s を再起動すると、設定が反映される。

```console
$ sudo tee /etc/rancher/k3s/config.yaml < k3s-config.yaml
# /etc/rancher/k3s/config.yaml
node-label:
  - role=demo
write-kubeconfig-mode: "0644"
$ sudo systemctl restart k3s
$ kubectl get nodes -L role
NAME    STATUS   ROLES           AGE   VERSION        ROLE
node1   Ready    control-plane   46m   v1.37.2+k3s1   demo
```

`node1` に、`role=demo` のラベルが付いた。設定は再起動のたびに読み直される。

## 設定ファイルを分ける

`/etc/rancher/k3s/config.yaml.d/` の下に、`.yaml` のファイルを置くと、名前の順に読み込まれて、`config.yaml` のあとに重なる。同じキーがあれば、あとのファイルの値が優先される。キーの末尾に `+` を付けると、前の値を置き換えず、リストに追記する。

```yaml
# /etc/rancher/k3s/config.yaml.d/10-extra.yaml
node-label+:
  - zone=a
```

このファイルは `role=demo` のラベルを残したまま、`zone=a` を足す。`+` を付けなければ、`role=demo` が `zone=a` に置き換わる。環境ごとの差分や、あとから足す設定を、別のファイルに分けられる。この例は書き方を示すもので、実行はしていない。

## コマンドラインとの併用

設定は設定ファイルのほかに、コマンドラインの引数と、環境変数（`K3S_` で始まる名前。`k3s server --help` に、各オプションの環境変数が出る）でも指定できる。設定ファイルと、コマンドラインの引数を併用すると、両方の値が読み込まれ、同じキーはコマンドラインの引数が優先される。繰り返せるオプション（`--node-label` など）は、設定ファイルとコマンドラインのあいだでは、`+` を付けなくても、設定ファイルの値にコマンドラインの値が追加される。

server が複数ある構成では、`--cluster-cidr` や `--disable` のように、server のあいだで一致していなければならない設定がある。一致していないと、あとから参加する server が、設定の食い違いのエラーで、参加できない。

## 片付け

実行例で足した設定を、元に戻す。

```console
$ sudo rm /etc/rancher/k3s/config.yaml
$ kubectl label node node1 role-
node/node1 unlabeled
```
