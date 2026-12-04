# GnuPG の導入

多くの環境ではパッケージマネージャーで入る。入ったら、まず `gpg --version` で確かめる。

## Homebrew

```console
$ brew install gnupg
```

Homebrew の `gnupg` は執筆時点で 2.5.24 だった。この formula は `pinentry` にも依存するので、一緒に入る。デスクトップの画面で尋ねさせたいときは、`pinentry-mac` を別に入れて、`gpg-agent.conf` の `pinentry-program` で指定する。設定のしかたは[「`pinentry-program`: パスフレーズの入力画面を選ぶ」](../agent/pinentry.md)で説明する。

## apt

Debian や Ubuntu では `gnupg` パッケージを入れる。

```console
$ sudo apt install gnupg
```

ディストリビューションのリリースによって、入るバージョンは異なる。Debian 13 では 2.4.7 が入る。

## ソースからビルドする

最新版や特定のバージョンが必要なら、[gnupg.org のダウンロードページ](https://gnupg.org/download/)から tarball を取得してビルドする。依存するライブラリは先に libgpg-error、npth、libgcrypt、libassuan、libksba の順で入れる。それぞれ `./configure`、`make`、`make install` の同じ手順でビルドできる。GnuPG 本体も同じ手順である。

```console
$ tar xjf gnupg-2.5.24.tar.bz2
$ cd gnupg-2.5.24
$ ./configure --prefix=/usr/local
$ make
$ sudo make install
```

ソースのトップにある `build-aux/speedo.mk` を使うと、依存ライブラリのダウンロードとビルドをまとめて行える。`make -f build-aux/speedo.mk native` で、ソースツリーの下の `PLAY/inst/` にすべてがビルドされる。

## 入ったことを確かめる

```console
$ gpg --version | head -3
gpg (GnuPG) 2.5.24
libgcrypt 1.12.4
Copyright (C) 2026 g10 Code GmbH
```

`--version` は、扱えるアルゴリズムと、設定を置くホームディレクトリ（`Home:` の行）も出力する。ホームディレクトリは `~/.gnupg` が既定で、環境変数 `GNUPGHOME` で変えられる。
