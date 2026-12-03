# `mise install` / `mise ls` / `mise prune`: 入れる・確かめる・片付ける

`mise use` は自分でツールを選ぶときのコマンドだった。ほかの人が書いた `mise.toml` があるリポジトリをクローンしたときは、設定を変えずに、書かれているツールをそろえたい。それが `mise install` である。

## `mise install`: 設定に書かれたツールをそろえる

次の `mise.toml` があるプロジェクト `~/src/api` を例にする。

```console
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
shellcheck = "latest"
$ mise ls --current
jq          1.7 (missing)     ~/src/api/mise.toml  1.7
node        22.23.5           ~/src/api/mise.toml  22
shellcheck  0.11.0 (missing)  ~/src/api/mise.toml  latest
```

`(missing)` は、指定はあるがインストールされていないことを表す。Node.js 22 は、ほかのプロジェクトで入れたものが既にある。引数なしの `mise install` は足りないものだけを入れる。

```console
$ mise install
mise by @jdx – installing 3 tools
mise ⇢ node@22            0ms · already installed
mise ✓ shellcheck@0.11.0  1.4s  shellcheck-v0.11.0.linux.x86_64.tar.xz
mise ✓ jq@1.7             1.6s  jq-linux-amd64
mise ████████████████ 3/3 · installed 2 tools · 1 already installed in 1.6s
```

インストールは並列に進むので、行の順番は実行するたびに変わる。

`mise install` は設定ファイルを書き換えない。引数を渡したときの動きは、次のようになる。

| コマンド | 入るもの |
|---|---|
| `mise install` | 設定に書かれていて、まだ入っていないツール |
| `mise install node` | 設定が選ぶバージョンの Node.js |
| `mise install node@24` | 24 系で最新のバージョン。古い 24 系が入っていても、新しいものを入れる |
| `mise install node@24.21.0` | そのバージョン |

## `mise ls`: インストールされているものを一覧する

`--current` を付けない `mise ls` はインストールされているバージョンをすべて表示する。

```console
$ mise ls
jq          1.7      ~/src/api/mise.toml  1.7
node        22.23.5  ~/src/api/mise.toml  22
node        24.22.3
node        26.13.1
ripgrep     16.0.0
shellcheck  0.11.0   ~/src/api/mise.toml  latest
```

三列目と四列目が埋まっている行が、いまのディレクトリで有効なバージョンである。空の行は、インストールされてはいるが、ここでは使われていない。ツールの名前を渡せば、そのツールだけに絞れる（`mise ls node`）。

## `mise where` / `mise which` / `mise tool`: 場所と素性を調べる

```console
$ mise where jq
/home/alice/.local/share/mise/installs/jq/1.7
$ mise which jq
/home/alice/.local/share/mise/installs/jq/1.7/jq
```

`mise where` はツールのインストール先を、`mise which` はコマンドの実体のパスを表示する。`mise which` に渡すのは、ツールの名前ではなくコマンドの名前である（ripgrep なら `mise which rg`）。

`mise tool` は、一つのツールについての情報をまとめて表示する。

```console
$ mise tool jq
Backend:            aqua:jqlang/jq
Description:        Command-line JSON processor
Installed Versions: 1.7
Active Version:     1.7
Requested Version:  1.7
Config Source:      ~/src/api/mise.toml
Tool Options:       [none]
Security:           checksum (sha256), github_attestations
```

`Backend` は取得元を、`Security` はダウンロードしたファイルをどう検証するかを表している。

## `mise unuse`: 設定から外す

`mise unuse` は `mise use` の逆で、設定から指定を消す。

```console
$ mise unuse --yes shellcheck
mise removed: shellcheck from ~/src/api/mise.toml
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise by @jdx – removing 1 tool
mise ✓ shellcheck@0.11.0  1ms
mise ████████████████ 1/1 · removed 1 tool in 1ms
$ cat mise.toml
[tools]
node = "22"
jq = "1.7"
```

設定から外したあと、mise はほかのプロジェクトがそのバージョンを使っていないかを調べ、どこからも使われていなければインストールも消す。mise はこれまでに読み込んだ設定ファイルの場所を覚えていて（`~/.local/state/mise/tracked-configs`）、それらを調べている。

**端末のない場所（スクリプトなど）で `--yes` を付けずに実行すると、設定からは外れるが、インストールは消されない。** 削除の確認に答える相手がいないためである。残ったものは次の `mise prune` で消せる。インストールを残したいときは `--no-prune` を付ける。

設定はそのままにして、インストールだけを消すのが `mise uninstall` である（`mise uninstall node@24.21.0`）。設定に指定が残っていれば、次の `mise install` でまた入る。

## `mise prune`: 使われていないバージョンを消す

バージョンを上げたり、`mise exec` で一度だけ試したりしていると、どの設定からも使われないバージョンがたまっていく。`mise ls --prunable` で、それを一覧できる。次の例は `mise exec jq@1.6 -- jq --version` を一度実行したあとの状態である。

```console
$ mise ls --prunable
jq  1.6
```

`mise prune --dry-run` は、消す理由も表示する。

```console
$ mise prune --dry-run
mise pruned configuration links [dryrun]
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise jq@1.6 is prunable: jq is required at 1.7 by ~/src/api/mise.toml
mise jq@1.6 [dryrun]  uninstall
mise jq@1.6 [dryrun]  remove ~/.local/share/mise/installs/jq/1.6, ~/.cache/mise/jq/1.6
mise jq@1.6 [dryrun]  ✓ done
```

jq は 1.7 が必要とされているだけなので、1.6 は消してよい、という判断である。問題がなければ `mise prune` で消す。

```console
$ mise prune --yes
mise pruned configuration links
mise scanning tracked configs resolving tools for this directory
mise scanning tracked configs listing installed versions
mise scanning tracked configs checking running processes
mise scanning tracked configs ✓ done
mise by @jdx – removing 1 tool
mise ✓ jq@1.6  0ms
mise ████████████████ 1/1 · removed 1 tool in 0ms
```

三つのコマンドの違いをまとめる。

| コマンド | 設定を書き換えるか | 消すインストール |
|---|---|---|
| `mise unuse node` | 指定を消す | どの設定からも使われなくなったバージョン |
| `mise uninstall node@22` | 書き換えない | 指定したバージョン |
| `mise prune` | 書き換えない | どの設定からも使われていないすべてのバージョン |
