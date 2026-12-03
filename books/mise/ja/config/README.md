# 設定ファイルの重なり方

`node --version` が、思っていたのと違うバージョンを返す。`mise.toml` には `24` と書いたはずなのに、26 が動いている。こういうとき、原因はたいてい、別の設定ファイルにある。mise は一つのディレクトリで、複数の設定ファイルを重ねて読むからである。

## 読み込まれるファイル

mise は次の順に設定を読み、あとから読んだものが前のものを上書きする。

1. システムの設定（`/etc/mise/config.toml`）
2. グローバル設定（`~/.config/mise/config.toml`）
3. ファイルシステムのルートからカレントディレクトリまでの、各ディレクトリにある設定ファイル

つまり、カレントディレクトリに近いファイルほど強い。

![グローバル設定の上に、親ディレクトリ、プロジェクト、mise.local.toml が重なり、近いファイルの値が使われる](../images/config-hierarchy.svg)

`mise config ls` は、読み込まれたファイルを、弱いものから順に表示する。

```console
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"
$ cd ~/src/hello
$ mise config ls
~/.config/mise/config.toml  node
~/src/hello/mise.toml       node, ripgrep
$ mise ls --current
node     24.22.3  ~/src/hello/mise.toml  24
ripgrep  16.0.0   ~/src/hello/mise.toml  latest
```

グローバル設定とプロジェクトの `mise.toml` の両方が `node` を指定していて、プロジェクトのものが使われている。`mise ls --current` の三列目が勝ったファイルである。ホームディレクトリでは、グローバル設定だけが読まれる。

```console
$ cd ~ && mise config ls && mise ls --current
~/.config/mise/config.toml  node
node  26.13.1  ~/.config/mise/config.toml  lts
```

## 値は項目ごとに重なる

上書きは、ファイルまるごとではなく、項目ごとに行われる。

| セクション | 重なり方 |
|---|---|
| `[tools]` | ツールごと。近いファイルの指定が、そのツールの指定を選択肢ごと置き換える。ほかのツールは引き継がれる |
| `[env]` | 変数ごと |
| `[tasks]` | タスクの名前ごと。近いディレクトリのタスクが、親のタスクを置き換える |
| `[settings]` | 設定ごと |

グローバル設定に `node` と `python` があり、プロジェクトに `node` だけがあれば、そのプロジェクトではプロジェクトの `node` と、グローバルの `python` が使われる。

親ディレクトリの設定も読まれるので、`~/work/mise.toml` に書いた環境変数は `~/work` の下のすべてのプロジェクトに渡る。仕事用と個人用で、Git のユーザーやクラウドのプロファイルを分けるのに使える。

## 一つのディレクトリの中のファイル

一つのディレクトリの中でも、複数の名前のファイルが読まれる。主なものを、強い順に並べる。

| ファイル | 用途 |
|---|---|
| `mise.local.toml` | 自分だけの上書き。Git の管理から外す |
| `mise.toml` | チームで共有する設定 |
| `mise/config.toml`、`.mise/config.toml`、`.config/mise.toml`、`.config/mise/config.toml` | 設定をサブディレクトリに置きたいとき |
| `.tool-versions` | asdf と共有するツールのバージョン |

`mise.toml` と `mise.local.toml` は先頭に `.` を付けた名前（`.mise.toml`、`.mise.local.toml`）でも読まれる。

## `mise use` と `mise set` が書き込む先

設定を書くコマンドは設定のある、いちばん近いディレクトリの、共有のファイルに書く。

```console
$ mkdir -p docs && cd docs && mise use jq@1.8
mise by @jdx – installing 1 tool
mise ⇢ jq@1.8.2  0ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 1ms
mise ~/src/hello/mise.toml tools: jq@1.8.2
```

`docs/` には設定ファイルがないので、新しく作るのではなく、親の `~/src/hello/mise.toml` に書き込まれた。書き込む先を自分で決めたいときは、次のオプションを使う。

| オプション | 書き込む先 |
|---|---|
| なし | 設定のあるいちばん近いディレクトリの `mise.toml`。どこにも設定がなければ、カレントディレクトリに `mise.toml` を作る。ホームディレクトリではグローバル設定に書く |
| `-g`、`--global` | グローバル設定 |
| `--env local` | `mise.local.toml` |
| `--env <名前>` | `mise.<名前>.toml` |
| `--path <ファイル>` | 指定したファイル |

## グローバル設定をプロジェクトより強くする

ふつうは、プロジェクトの設定がグローバル設定に勝つ。どのプロジェクトでも自分の値を通したいとき（たとえば、クラウドのプロファイルを必ず自分のものにしたいとき）は、グローバル設定の隣に `config.override.toml` を置く。このファイルの値はプロジェクトの `mise.toml` と `mise.local.toml` より強い。

```toml
# ~/.config/mise/config.override.toml に書く
[env]
AWS_PROFILE = "personal"
```

`mise set --override AWS_PROFILE=personal` のように、`--override` を付けると、コマンドでこのファイルに書ける。

## 設定を分割する

グローバル設定が長くなったら、`~/.config/mise/conf.d/` に `*.toml` を置いて分けられる。ファイルは名前の順に読まれ、そのあとに `config.toml` が読まれる。同じ項目があれば、`config.toml` のものが使われる。プロジェクトでも、`mise/conf.d/`、`.mise/conf.d/`、`.config/mise/conf.d/` が同じように読まれる。

## 必要な `mise` のバージョンを書く

新しい機能を使った `mise.toml` を古い mise で読んだときに、分かりにくいエラーになるのを避けたい。`min_version` を書いておくと、それより古い mise は、更新の方法を表示してエラーで止まる。

```toml
min_version = "2026.10.0"
```

止めずに警告だけを出したいときは、`min_version = { soft = "2026.10.0" }` と書く。
