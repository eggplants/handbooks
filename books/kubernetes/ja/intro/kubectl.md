# `kubectl` の導入

`kubectl` は、Kubernetes の API サーバーにリクエストを送るコマンドラインツールである。Pod を作る、状態を調べる、ログを読むといった、クラスターへの操作はほとんどこのコマンドで行う。Kubernetes 本体と同じリポジトリで開発され、バージョン番号も本体と同じである。入れる前に、クラスターのバージョンとの組み合わせ（[「動作環境」](requirements.md)）を確かめておく。

## Homebrew

macOS と Linux の Homebrew には、`kubectl` の名前で入れられる formula がある。

```console
$ brew install kubectl
```

formula の本来の名前は `kubernetes-cli` で、`kubectl` はその別名である。Homebrew は最新のバージョンを入れる。

## `mise`

`mise` の registry に `kubectl` がある。バージョンを固定して入れられる。

```console
$ mise use --global kubectl@1.37.2
```

## 公式のバイナリ

Linux では、実行ファイルを直接ダウンロードして置くのが基本の方法である。バージョンと CPU（amd64 か arm64 など）は、URL に書く。ダウンロードした実行ファイルは、同じ場所で配布されている SHA-256 のチェックサムで確かめる。

```console
$ curl -fsSLO https://dl.k8s.io/release/v1.37.2/bin/linux/amd64/kubectl
$ curl -fsSLO https://dl.k8s.io/release/v1.37.2/bin/linux/amd64/kubectl.sha256
$ echo "$(cat kubectl.sha256)  kubectl" | sha256sum --check
kubectl: OK
```

`kubectl: OK` が出たら、`PATH` の通ったディレクトリに置く。ここでは `~/.local/bin` に置く。`install` に `-D` を付けると、置き先のディレクトリがなければ作る。システム全体で使うなら、`sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl` のように `/usr/local/bin` に置く。

```console
$ install -D -m 0755 kubectl ~/.local/bin/kubectl
$ ~/.local/bin/kubectl version --client
Client Version: v1.37.2
Kustomize Version: v5.8.1
```

## ほかのパッケージマネージャー

次の方法でも入れられる。

| 方法 | コマンド |
|---|---|
| apt | Kubernetes のリポジトリを登録して `sudo apt-get install -y kubectl` |
| dnf | Kubernetes のリポジトリを登録して `sudo dnf install -y kubectl` |
| zypper | Kubernetes のリポジトリを登録して `sudo zypper install -y kubectl` |
| snap | `sudo snap install kubectl --classic` |
| Scoop | `scoop install kubectl` |
| winget | `winget install -e --id Kubernetes.kubectl` |
| Chocolatey | `choco install kubernetes-cli` |

apt、dnf、zypper のリポジトリ（<https://pkgs.k8s.io>）は、マイナーバージョンごとに URL が分かれている。たとえば 1.37 系は `https://pkgs.k8s.io/core:/stable:/v1.37/deb/`（apt の場合）である。別のマイナーバージョンへ上げるときは、リポジトリの URL を書き換える。

## 入ったことの確かめ方

`kubectl version --client` は、クライアントのバージョンだけを表示する。

```console
$ kubectl version --client
Client Version: v1.37.2
Kustomize Version: v5.8.1
```

`Kustomize Version` は、`kubectl` が内蔵している Kustomize のバージョンで、[「Kustomize: ベースとオーバーレイ」](../kustomize/README.md)で使う。

`--client` を付けないと、接続先の API サーバーのバージョンも表示する。接続先を書いた kubeconfig がない状態では、`kubectl` は `localhost:8080` の API サーバーに接続しようとする。何も動いていなければ、クライアントのバージョンのあとに、接続できなかったというエラーが出る。ここでは、存在しないファイルを `KUBECONFIG` に指定して、この状態を再現している。

```console
$ KUBECONFIG=$HOME/none kubectl version
Client Version: v1.37.2
Kustomize Version: v5.8.1
The connection to the server localhost:8080 was refused - did you specify the right host or port?
```

k3s で kubeconfig を作る手順は、[「k3s でクラスターを立てる」](k3s.md)で説明する。

## シェルの補完

`kubectl` は、サブコマンドやリソースの名前を補完するスクリプトを `kubectl completion` で出力する。シェルの設定ファイルに次の行を足すと、新しいシェルで補完が使える。bash では先に bash-completion パッケージを入れておく。

```bash
# ~/.bashrc に書く
source <(kubectl completion bash)
```

```zsh
# ~/.zshrc に書く
source <(kubectl completion zsh)
```

zsh で `compdef: command not found` と出たときは、`~/.zshrc` の先頭で `autoload -Uz compinit` と `compinit` を実行する。

`k` のような短い別名を付けるなら、別名でも補完が使えるようにする。zsh は別名でも自動で補完される。bash では `complete` を追加する。

```bash
# ~/.bashrc に書く
alias k=kubectl
complete -o default -F __start_kubectl k
```
