# `[bootstrap.packages]`: OS のパッケージを入れる

`tmux` や `jq` のように、どのプロジェクトでも使う、マシンに一つあればよいコマンドがある。こうしたものは、OS のパッケージマネージャーで入れるのが自然である。`[bootstrap.packages]` は、どのパッケージが入っていてほしいかを宣言する。インストールの実行は、mise がパッケージマネージャーを呼び出して行う。

## パッケージを宣言する

グローバル設定に足す。

```toml
[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
```

キーは `パッケージマネージャー:パッケージ名` で、値はバージョンである。`"latest"` は「入っていればよい」という意味で、どのバージョンが入っていても満たされる。

## 状態を見て、適用する

```console
$ mise bootstrap packages status
apt  tmux     missing
apt  jq       missing
```

`mise bootstrap packages apply --dry-run` は、mise が実行するコマンドをそのまま表示する。

```console
$ mise bootstrap packages apply --dry-run
sudo env DEBIAN_FRONTEND=noninteractive apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq
```

mise は、自分ではパッケージを扱わない。`apt-get` のコマンドを組み立てて、`sudo` を付けて実行する。何が実行されるかが、実行の前に読める。

適用は `mise bootstrap packages apply` でも、全体の `mise bootstrap` でもよい。ここでは、`--only` でパッケージの部分だけを実行する。

```console
$ mise bootstrap --only packages
mise bootstrap: system packages
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get update
Reading package lists...
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq
Reading package lists...
Building dependency tree...
Reading state information...
The following additional packages will be installed:
  libevent-core-2.1-7t64 libjq1 libonig5 libutempter0
The following NEW packages will be installed:
  jq libevent-core-2.1-7t64 libjq1 libonig5 libutempter0 tmux
0 upgraded, 6 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tmux, jq
```

（`apt-get` の、ダウンロードと展開の行と、`config.local.toml` についての知らせは省いた。）

```console
$ mise bootstrap packages status
apt  tmux  3.4-1ubuntu0.2          installed
apt  jq    1.7.1-3ubuntu0.24.04.3  installed
$ tmux -V
tmux 3.4
```

**`"latest"` は、最新に保つという意味ではない。** `apply` は、入っていないパッケージを入れるだけで、入っているものを新しくはしない。新しくするには、`mise bootstrap packages upgrade` を実行する。

## コマンドでパッケージを足す

`mise bootstrap packages use` は、`mise use` のパッケージ版である。設定に書き足して、インストールする。

```console
$ mise bootstrap packages use apt:tree
mise ~/.config/mise/config.toml: added apt:tree
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tree
Reading package lists...
Building dependency tree...
Reading state information...
The following NEW packages will be installed:
  tree
0 upgraded, 1 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tree
$ grep -A4 "bootstrap.packages" ~/.config/mise/config.toml
[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
"apt:tree" = "latest"
```

（ここでも、`apt-get` の途中の行と、`config.local.toml` についての知らせは省いた。）

`apt install` を直接実行すると、そのパッケージは宣言に残らず、次のマシンには入らない。`mise bootstrap packages use` を使えば、手元に入れることと、宣言に残すことが、一度に済む。

## 複数の OS で同じ設定を使う

設定を複数のマシンで共有すると、OS によってパッケージマネージャーが違う、という問題にぶつかる。書き方は二つある。

一つは、パッケージマネージャーごとに宣言を並べることである。そのマシンにないパッケージマネージャーの宣言は、飛ばされる。`os` を付けて、対象の OS を明示することもできる。

```toml
[bootstrap.packages]
"apt:tmux" = "latest"
"brew:tmux" = { os = "macos" }
```

もう一つは、パッケージマネージャーを書かないことである。mise がそのマシンで使えるものを一つ選ぶ。Ubuntu なら apt、Fedora なら dnf、macOS なら Homebrew になる。パッケージの名前がパッケージマネージャーによって違うときは、`names` で対応を書く。

```toml
[bootstrap.packages]
git = "latest"
openssl = { names = { apt = "libssl-dev", dnf = "openssl-devel" } }
```

対応しているパッケージマネージャーは、Linux の apt、dnf、pacman、zypper、apk、AUR、Flatpak、Snap、Nix、macOS と Linux の Homebrew、macOS の Homebrew Cask、MacPorts、Mac App Store（`mas`）、Windows の WinGet、Scoop、Chocolatey である。

## `mise bootstrap plan`: 変更の一覧を得る

`mise bootstrap plan` は、パッケージやリポジトリのように、状態を比べられる宣言について、何が作られ、何が変わるかを一覧する。

```console
$ mise bootstrap plan
create  package:apt:tmux     missing  installed (any version)
create  package:apt:jq       missing  installed (any version)
Plan: 2 create, 0 update, 0 unchanged, 0 remove, 0 run, 0 unknown
```

これは、パッケージを入れる前に実行したときの出力である。入れたあとは、すべて `unchanged` になる。

```console
$ mise bootstrap plan --detailed-exitcode; echo "exit=$?"
unchanged  package:apt:tmux     installed (3.4-1ubuntu0.2)          installed (any version)
unchanged  package:apt:jq       installed (1.7.1-3ubuntu0.24.04.3)  installed (any version)
unchanged  package:apt:tree     installed (2.1.1-2ubuntu3.24.04.2)  installed (any version)
Plan: 0 create, 0 update, 3 unchanged, 0 remove, 0 run, 0 unknown
exit=0
```

`--detailed-exitcode` を付けると、変更がなければ 0、変更があれば 2、計画に失敗すれば 1 で終わる。`--json` と合わせて、スクリプトから状態を調べるのに使える。

`plan` が扱うのは、パッケージ、リポジトリ、システムのファイル、サービスなどである。dotfiles、シェルの設定、ツール、`bootstrap` タスクは含まれない。それらを含めて全体を見るには、`mise bootstrap --dry-run` を使う。
