# `mise exec` / `mise shell`: 一時的に使う

設定を書き換えるほどではないが、別のバージョンで一度だけ動かしたい、ということがある。バグの報告を古いバージョンで再現するときや、新しいバージョンでテストが通るかを見るときである。

## `mise exec`: コマンドを一つだけ実行する

`mise exec` は、ツールを `PATH` に置き、環境変数を設定した状態で、`--` のあとのコマンドを実行する。引数にツールを渡さなければ、設定ファイルのとおりになる。

```console
$ mise exec -- jq --version
jq-1.7
```

ツールとバージョンを渡すと、設定の指定の代わりに、そのバージョンが使われる。インストールされていなければ、その場でインストールされる。`x` は `exec` の別名である。

```console
$ mise x jq@1.6 -- jq --version
mise by @jdx – installing 1 tool
mise ✓ jq@1.6  761ms  jq-linux64
mise ████████████████ 1/1 · installed 1 tool in 762ms
jq-1.6
```

設定ファイルは変わらないので、次に `mise exec -- jq --version` を実行すれば 1.7 に戻る。試した 1.6 はインストールされたまま残る。

```console
$ mise ls jq
jq  1.6
jq  1.7  ~/src/api/mise.toml  1.7
```

`mise exec` が向いているのは、シェルに組み込まれていない場所である。シェルスクリプト、CI、`cron` から呼ぶコマンドでは、`mise exec --` を前に付ければ、プロジェクトのツールと環境変数がそろう。コマンドをいくつも続けて実行するなら、`sh -c` に渡す。

```console
$ mise exec -- sh -c "which node jq"
/home/alice/.local/share/mise/installs/node/22/bin/node
/home/alice/.local/share/mise/installs/jq/1.7/jq
```

## `mise shell`: いまのシェルでだけ切り替える

シェルに組み込んでいるときは、`mise shell` で、そのシェルのあいだだけバージョンを切り替えられる。

```console
$ cd ~/src/api
$ node --version
v22.23.5
$ mise shell node@24
$ node --version
v24.22.3
```

`mise shell` は、環境変数 `MISE_NODE_VERSION` をいまのシェルに設定している。`mise ls --current` の三列目に、設定ファイルの代わりにこの変数が出る。

```console
$ mise ls --current node
node  24.22.3  MISE_NODE_VERSION=24.22.3  24.22.3
```

元に戻すには `--unset` を付ける。シェルを閉じても戻る。

```console
$ mise shell --unset node
$ node --version
v22.23.5
```

`mise shell` は、シェルに組み込んでいないと使えない。いまのシェルの環境変数を書き換えるには、`mise activate` が定義するシェル関数を通る必要があるためである。組み込んでいないシェルで実行すると、`mise is not activated in this shell session.` というエラーになる。

## `mise en`: 環境を整えたシェルを開く

`mise en` は、いまのディレクトリのツールと環境変数を設定した、新しいシェルを起動する。シェルに組み込みたくないが、しばらくそのプロジェクトで作業したい、というときに使う。このシェルの中でディレクトリを移っても環境は変わらず、`exit` で抜けると元のシェルに戻る。

三つの使い分けは次のようになる。

| 方法 | 効く範囲 | 向いている場面 |
|---|---|---|
| `mise exec -- <コマンド>` | そのコマンドとその子プロセス | スクリプト、CI、一度だけの確認 |
| `mise shell <ツール>@<バージョン>` | いまのシェル | 組み込み済みのシェルで、しばらく別のバージョンを使う |
| `mise en` | 新しく開いたシェル | 組み込まずに、プロジェクトの環境で作業する |
