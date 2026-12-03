# `.tool-versions` や `.nvmrc` を読む

mise を使い始めるプロジェクトには、たいてい先客がいる。asdf の `.tool-versions` や、nvm の `.nvmrc` である。チームの全員が同じ日に mise へ移るわけではないので、しばらくは両方のツールが同じファイルを読める状態にしておきたい。

## `.tool-versions`: `asdf` の設定ファイル

mise は asdf の `.tool-versions` を、設定なしでそのまま読む。

```console
$ cat .tool-versions
nodejs 22.23.5
jq 1.8.2
$ mise ls --current
jq    1.8.2    ~/src/legacy/.tool-versions  1.8.2
node  22.23.5  ~/src/legacy/.tool-versions  22.23.5
```

asdf での名前 `nodejs` は mise の `node` として扱われている。

`mise.toml` がなく `.tool-versions` だけがあるディレクトリでは、`mise use` も `.tool-versions` に書き込む。

```console
$ mise use shellcheck@0.11.0
mise by @jdx – installing 1 tool
mise ✓ shellcheck@0.11.0  395ms  shellcheck-v0.11.0.linux.x86_64.tar.xz
mise ████████████████ 1/1 · installed 1 tool in 396ms
mise ~/src/legacy/.tool-versions tools: shellcheck@0.11.0
$ cat .tool-versions
nodejs     22.23.5
jq         1.8.2
shellcheck 0.11.0
```

`mise.toml` に書いてほしいときは、先に空の `mise.toml` を作っておく（`touch mise.toml`）。同じディレクトリに両方があって、同じツールを指定していれば、`mise.toml` が使われる。

**asdf と共有する `.tool-versions` には完全なバージョンだけを書く。** mise は `.tool-versions` の中でも `22` や `latest` のような指定を受け付けるが、asdf は完全なバージョンしか読めない。また、`.tool-versions` に書けるのはツールのバージョンだけで、環境変数やタスクは書けず、ロックファイルの対象にもならない。

## `.nvmrc` や `.python-version`: ほかのツールのバージョンファイル

`.nvmrc`、`.node-version`、`.python-version`、`.ruby-version` のように、ほかのバージョン管理ツールが使うファイルを、mise のドキュメントは慣用のバージョンファイル（idiomatic version file）と呼んでいる。こちらは、何も設定しなければ読まれない。

```console
$ cat .nvmrc
24
$ mise ls --current
node  26.13.1  ~/.config/mise/config.toml  lts
```

`.nvmrc` は無視され、グローバル設定の指定が使われている。読ませるには、ツールごとに有効にする。

```console
$ mise settings add idiomatic_version_file_enable_tools node
$ mise ls --current
node  24.22.3  ~/src/legacy/.nvmrc  24
```

この設定はグローバル設定に書かれる。

```toml
[settings]
idiomatic_version_file_enable_tools = ["node"]
```

プロジェクトの `mise.toml` の `[settings]` に書いてもよい。そうすれば、クローンした全員の環境で `.nvmrc` が読まれる。

主なツールが読むファイルは次のとおりである。

| ツール | 読むファイル |
|---|---|
| `node` | `.nvmrc`、`.node-version`、`package.json` |
| `python` | `.python-version`、`.python-versions` |
| `ruby` | `.ruby-version`、`Gemfile` |
| `go` | `.go-version`、`go.mod`、`go.work` |
| `java` | `.java-version`、`.sdkmanrc` |
| `rust` | `rust-toolchain.toml` |
| `terraform` | `.terraform-version` |

**有効にすると、`package.json` や `go.mod` のような、バージョン専用ではないファイルも読まれる。** Node.js を有効にしたディレクトリで `mise config ls` を実行すると、`package.json` が設定ファイルの一つとして表示される。特定のファイルだけを外すには、`idiomatic_version_file_disable_files` に `ツール:ファイル名` の形で足す。

```console
$ mise settings add idiomatic_version_file_disable_files node:package.json
```

mise が読むのは、そのプロジェクトの開発に使うバージョンを宣言している項目である。`package.json` の `engines` や、`go.mod` の `go 1.24` のような二つの数字の行は、対応する最低のバージョンを表すものなので読まれない。
