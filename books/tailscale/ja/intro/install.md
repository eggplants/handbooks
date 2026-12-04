# Tailscale の導入

入れるものは二つある。常駐する `tailscaled` と、それを操作する `tailscale` コマンドで、たいていのパッケージは両方をまとめて入れる。

## 公式のパッケージとスクリプト

Linux では、Tailscale 社が <https://pkgs.tailscale.com> で、ディストリビューションごとのパッケージを配っている。リポジトリの追加から導入までを一度に行うスクリプトもある。

```console
$ curl -fsSL https://tailscale.com/install.sh | sh
```

スクリプトは中身を読んでから実行するとよい。パッケージには systemd のユニット（`tailscaled.service`）が含まれ、`/etc/default/tailscaled` の `PORT` と `FLAGS` を読んで起動する。既定の `PORT` は `41641`（UDP）である。サービスは次のコマンドで有効にする。

```console
$ sudo systemctl enable --now tailscaled
```

## Homebrew

macOS と Linux の Homebrew には、`tailscale` という formula がある（コマンドラインだけの版）。macOS のメニューバーのアプリは、別に cask の `tailscale-app` として配られている。

```console
$ brew install tailscale
$ brew install --cask tailscale-app
```

## Docker イメージ

`tailscale/tailscale` という公式のイメージが Docker Hub にある。コンテナの中から tailnet に入れたいときに使う（[「コンテナを tailnet に参加させる」](../recipes/container.md)）。

## ソースからビルドする

Go があれば、リポジトリから自分でビルドできる。リリースのバージョンやコミットの情報を実行ファイルに埋め込むには、`go install` ではなく、リポジトリにある `build_dist.sh` を使う。本書の実行例は v1.104.7 のタグをこの方法でビルドしたものである。

```console
$ git clone --branch v1.104.7 https://github.com/tailscale/tailscale
$ cd tailscale
$ ./build_dist.sh -o tailscale tailscale.com/cmd/tailscale
$ ./build_dist.sh -o tailscaled tailscale.com/cmd/tailscaled
```

## 導入を確かめる

入ったら、`tailscale version` でバージョンを見る。`tailscaled --version` も同じ情報を出す。

```console
$ tailscale version
1.104.7
  tailscale commit: cbc74fe48ef1b1649f69a4d9a602319427e25102
  long version: 1.104.7-tcbc74fe48
  go version: go1.27.4
$ tailscaled --version
1.104.7
  tailscale commit: cbc74fe48ef1b1649f69a4d9a602319427e25102
  long version: 1.104.7-tcbc74fe48
  go version: go1.27.4
```

デーモンが動いていなければ、`tailscale` コマンドはつながる先がなく、そのことを伝えるメッセージを出す。次の例は `tailscaled` を起動する前のコンテナで実行したものである。

```console
$ tailscale status
failed to connect to local tailscaled; it doesn't appear to be running
```

## シェルの補完を入れる

`tailscale completion <シェル>` は、補完のスクリプトを標準出力に書く。Bash なら、`/etc/bash_completion.d/tailscale` に書き出す。

```console
$ tailscale completion bash | sudo tee /etc/bash_completion.d/tailscale > /dev/null
```

Zsh、Fish、PowerShell 向けの出力もあり、`tailscale completion --help` に読み込み方が書かれている。
