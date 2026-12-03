# `mise` とはなにか

mise は開発ツールのインストール、環境変数の設定、タスクの実行を一つにまとめたコマンドラインツールである。名前は「ミーズ」と読む。料理を始める前に材料と道具をすべて並べておくことを指すフランス語、mise en place（ミザンプラス）を縮めたものである。

Jeff Dickey（[@jdx](https://github.com/jdx)）が開発しており、ソースは <https://github.com/jdx/mise> にある。Rust で書かれていて、ライセンスは MIT である。公式ドキュメントは <https://mise.jdx.dev> で公開されている。

## 一つの設定ファイルに三つのことを書く

中心になるのは、プロジェクトのルートに置く `mise.toml` である。次の設定は Node.js 24 を使い、`NODE_ENV` を設定し、`test` というタスクを定義している。

```toml
[tools]
node = "24"

[env]
NODE_ENV = "development"

[tasks.test]
description = "Run the tests"
run = "node --test"
```

このファイルのあるディレクトリで `mise run test` を実行すると、mise は Node.js 24 がなければインストールし、`NODE_ENV` を設定してから `node --test` を実行する。

```console
$ mise run test
[test] $ node --test
✔ greet (0.627908ms)
ℹ tests 1
ℹ suites 0
ℹ pass 1
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 61.43372
```

三つのセクションは、それぞれ別のツールが担ってきた仕事にあたる。

| セクション | すること | これまで使われてきたツール |
|---|---|---|
| `[tools]` | ツールをインストールし、ディレクトリごとにバージョンを切り替える | `asdf`、`nvm`、`pyenv`、`rbenv` |
| `[env]` | ディレクトリごとに環境変数を設定する | `direnv`、`dotenv` |
| `[tasks]` | プロジェクトのコマンドに名前を付けて実行する | `make`、`just`、npm scripts |

一つにまとまっていると、互いの設定を参照できる。タスクは `[tools]` のツールと `[env]` の変数がそろった状態で実行されるので、「先に `nvm use` をしてから `make test`」のような前提を README に書かなくて済む。

## ツールはどこから来るのか

`node` や `python` のような言語処理系は、mise 自身がインストールの方法を知っている。それ以外のツールはレジストリと呼ばれる対応表を引いて、取得元を決める。対象バージョンのレジストリには 1000 を超える名前が登録されていて、`ripgrep` や `jq` のような名前を書くだけでインストールできる。

```console
$ mise use ripgrep
mise by @jdx – installing 1 tool
mise ✓ ripgrep@16.0.0  600ms  ripgrep-16.0.0-x86_64-unknown-linux-gnu.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 601ms
mise ~/src/hello/mise.toml tools: ripgrep@16.0.0
```

レジストリにないツールも、`npm:prettier` や `github:casey/just` のように取得元を付けて書けばインストールできる。この取得元ごとの仕組みをバックエンドと呼ぶ。詳しくは[「バックエンド: `npm:` や `github:` から入れる」](../tools/backends.md)で説明する。

## マシン全体にも同じ考え方を使う

プロジェクトの `mise.toml` と同じ形式のファイルを、`~/.config/mise/config.toml` にも置ける。こちらはグローバル設定と呼ばれ、どのディレクトリでも読み込まれる。

グローバル設定にはプロジェクトと同じ `[tools]`、`[env]`、`[tasks]` に加えて、マシンのセットアップを書ける。`[dotfiles]` は、`~/.bashrc` のような設定ファイルの履歴を取ったり、リポジトリから配ったりする。`[bootstrap]` は、OS のパッケージ、Git リポジトリのクローン、シェルの設定を宣言する。`mise bootstrap` を実行すると、宣言した状態にマシンが合わせられる。

```console
$ mise bootstrap status
packages  apt:tmux        3.4-1ubuntu0.2              installed
packages  apt:jq          1.7.1-3ubuntu0.24.04.3      installed
packages  apt:tree        2.1.1-2ubuntu3.24.04.2      installed
repos     ~/src/dotfiles  main                        current
repos     ~/src/hello     main                        current
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
```

この二つは、第 2 部の[「dotfiles」](../dotfiles/README.md)と[「bootstrap」](../bootstrap/README.md)の章で扱う。プロジェクトで mise を使うだけなら、読まなくても困らない。
