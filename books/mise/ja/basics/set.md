# `mise set`: 環境変数を設定に書く

プロジェクトごとに違う環境変数を、シェルの設定ファイルに書くわけにはいかない。`NODE_ENV` や接続先の URL はそのプロジェクトにいるあいだだけ設定されていてほしい。mise は `mise.toml` の `[env]` に書いた変数を、そのプロジェクトで実行するコマンドに渡す。

## 変数を足す

`mise set` に `名前=値` を渡す。

```console
$ mise set NODE_ENV=development
$ cat mise.toml
[tools]
node = "24"
ripgrep = "latest"

[env]
NODE_ENV = "development"
```

`[env]` のセクションが足された。`mise exec` で実行したコマンドには、ツールと一緒にこの変数が渡る。

```console
$ mise exec -- node -p process.env.NODE_ENV
development
```

## 設定された変数を確かめる

引数なしの `mise set` は変数と値と、それが書かれているファイルを一覧する。名前だけを渡すと、その値を表示する。

```console
$ mise set GREETING=Hello
$ mise set
NODE_ENV  development ~/src/hello/mise.toml
GREETING  Hello       ~/src/hello/mise.toml
$ mise set GREETING
Hello
```

`mise env` は、mise が用意する環境の全体を、シェルが読める形で出力する。`[env]` の変数に加えて、ツールのための `PATH` も含まれる。

```console
$ mise env
export GREETING=Hello
export NODE_ENV=development
export PATH='/home/alice/.local/share/mise/installs/node/24/bin:/home/alice/.local/share/mise/installs/ripgrep/latest/.mise-bins:/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin'
```

`PATH` の先頭に、Node.js と ripgrep のディレクトリが足されている。`mise exec` や、あとで出てくるシェルへの組み込みは、この出力と同じ内容を環境に反映している。

## 変数を消す

`mise unset` は、`[env]` から変数を消す。

```console
$ mise unset GREETING
$ mise set
NODE_ENV  development ~/src/hello/mise.toml
```

**`mise.toml` はリポジトリにコミットするファイルなので、API キーやパスワードをそのまま書かない。** 自分だけの値は Git の管理から外した `mise.local.toml` や `.env` に置く。書き方は[「`_.file` / `_.path` / `_.source`: ファイルやスクリプトから読む」](../env/directives.md)と[「`mise.local.toml` と `MISE_ENV`: 人と環境で設定を分ける」](../config/environments.md)で説明する。
