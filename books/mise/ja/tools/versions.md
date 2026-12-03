# バージョンの指定

バージョンをどこまで細かく書くかは、プロジェクトによって違う。メジャーバージョンだけ合っていればよいこともあれば、パッチまで決めたいこともある。mise の指定は、書いた細かさがそのまま意味になる。

## 指定の書き方

| 指定 | 例 | 選ばれるもの |
|---|---|---|
| 完全なバージョン | `"24.22.3"` | そのバージョン |
| 前方一致 | `"24"`、`"3.14"` | その数字で始まるバージョン |
| `latest` | `"latest"` | バックエンドが最新とみなすバージョン |
| 別名 | `"lts"` | 別名が指す指定。Node.js の `lts` は現在の LTS のメジャーバージョンを指す |
| `prefix:` | `"prefix:1.20"` | 前方一致。同じ名前のバージョンがあっても、それで始まるものから選ぶ |
| `ref:` | `"ref:main"` | ブランチやタグからのビルド。ソースからビルドするバックエンドだけが対応する |
| `path:` | `"path:/opt/node"` | 既にあるディレクトリを、インストール先として使う |
| `system` | `"system"` | mise のものを使わず、`PATH` に元からあるコマンドを使う |
| `sub-` | `"sub-2:lts"` | 別の指定が指すバージョンから、数を引いたもの |

同じ書き方が `mise.toml` の値にも、コマンドラインの `@` のあとにも使える。

前方一致は区切りの位置で比べる。`1.2` は `1.2.3` に一致するが、`1.20` には一致しない。また、前方一致と `latest` は `1.0.0-rc1` のようなプレリリースを選ばない。

## 指定がどのバージョンになるかを調べる

`mise latest` は、指定に合う最新のバージョンを、インストールせずに表示する。

```console
$ mise latest node@24
24.22.3
$ mise latest node
26.13.1
$ mise latest node@lts
26.13.1
```

公開されているバージョンの一覧は、`mise ls-remote` で見られる。二つめの引数で前方一致の絞り込みができる。

```console
$ mise ls-remote node 24 | tail -3
mise WARN  1 newer node release hidden by minimum_release_age
24.22.1
24.22.2
24.22.3
```

警告は、公開されて間もないバージョンが一覧から外されたことを知らせている。この仕組みは[「`mise outdated` / `mise upgrade`: 新しくする」](upgrade.md)で説明する。

## `--pin`: 完全なバージョンを書く

`mise use node@24` は、設定に `24` と書く。そのとき選ばれたバージョンを書きたいときは、`--pin` を付ける。

```console
$ mise use --pin node@24
mise by @jdx – installing 1 tool
mise ⇢ node@24.22.3  3ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 4ms
mise ~/src/sandbox/mise.toml tools: node@24.22.3
$ cat mise.toml
[tools]
node = "24.22.3"
```

完全なバージョンを書くと、どのマシンでも同じものが使われる。その代わり、パッチの更新のたびに設定ファイルを書き換えることになる。設定は `24` のままにして、選ばれたバージョンを別のファイルに記録する方法が、[「`mise.lock`: 解決したバージョンを固定する」](lock.md)のロックファイルである。

## 一つのツールに複数のバージョンを指定する

`mise use` に同じツールを二つ渡すと、値は配列になる。

```console
$ mise use node@24 node@22
mise by @jdx – installing 2 tools
mise ⇢ node@24.22.3  2ms · already installed
mise node@22.23.5 v22.23.5
mise node@22.23.5 10.9.9
mise ✓ node@22.23.5  1.6s  node-v22.23.5-linux-x64.tar.gz
mise ████████████████ 2/2 · installed 1 tool · 1 already installed in 1.6s
mise ~/src/sandbox/mise.toml tools: node@24.22.3, node@22.23.5
$ cat mise.toml
[tools]
node = ["24", "22"]
$ mise exec -- node --version
v24.22.3
```

両方がインストールされ、`PATH` では配列の先頭のバージョンが前に来る。`node` と打って動くのは 24 である。Python のように、`python3.13` といったバージョン入りのコマンドを持つツールでは、二つめ以降のバージョンをその名前で呼び出せる。

## `prefix:`: 同じ名前のバージョンがあるとき

前方一致には例外がある。指定とちょうど同じ名前のバージョンが公開されていれば、それが選ばれる。jq には `1.7` と `1.7.1` の両方がある。

```console
$ mise ls-remote jq 1.7
1.7
1.7.1
$ mise latest jq@1.7
1.7
```

**`jq = "1.7"` と書いて新しくインストールすると、1.7.1 ではなく 1.7 が入る。** 1.7 系の最新がほしいときは、`prefix:` を付ける。

```console
$ mise exec jq@prefix:1.7 -- jq --version
mise by @jdx – installing 1 tool
mise ✓ jq@1.7.1  2.0s  jq-linux-amd64
mise ████████████████ 1/1 · installed 1 tool in 2.0s
jq-1.7.1
```

`mise latest` は、`prefix:` を付けた指定にも 1.7 と答えた（`mise latest jq@prefix:1.7`）。このような名前の付け方をしているツールでは、`mise ls --current` で実際に使われるバージョンを確かめるのが確実である。

## 環境変数で上書きする

`MISE_<ツール>_VERSION` という環境変数はすべての設定ファイルの指定より優先される。設定を変えずに、別のバージョンで一度だけ試すときに使える。

```console
$ MISE_NODE_VERSION=26 mise exec -- node --version
v26.13.1
```

## 使えない書き方

npm の `^24` や `>=20` のような範囲指定は使えない。mise は警告を出したうえで、その文字列をそのままバージョンとして扱うので、インストールに失敗する。

```console
$ mise use node@^24
mise WARN  semver range "^24" is not supported for node (source: command argument); use a concrete version or version prefix
mise by @jdx – installing 1 tool
mise ✗ node@^24  1.0s · failed: HTTP status client error (404 Not Found) for url (https://nodejs.org/dist/v%5E24/node-v%5E24.tar.gz)
mise ████████████████ 1/1 · installed 0 tools · 1 failed in 1.0s
mise ERROR Failed to install core:node@^24: HTTP status client error (404 Not Found) for url (https://nodejs.org/dist/v%5E24/node-v%5E24.tar.gz)
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

失敗したときは、`mise.toml` は書き換えられない。「24 系ならどれでも」と言いたいときは、`24` と書けば足りる。
