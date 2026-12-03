# `mise dot apply`: リポジトリから配る

追跡はいまあるファイルを守る方法だった。新しいマシンにも同じ設定を置きたい、設定をレビューできる形で残したい、となると、設定ファイルの原本を一つのリポジトリに集めたくなる。配置はそのリポジトリの中身から、ホームディレクトリのファイルを作る。

## dotfiles のリポジトリを用意する

`~/src/dotfiles` に、三つの設定ファイルと `mise.toml` を置く。

```console
$ cd ~/src/dotfiles
$ find . -path ./.git -prune -o -type f -print | sort
./git/aliases
./mise.toml
./nvim/init.lua
./ssh/config.tmpl
$ cat mise.toml
[dotfiles]
"~/.config/git/aliases" = { source = "git/aliases", mode = "copy" }
"~/.config/nvim" = { source = "nvim" }
"~/.ssh/config" = { source = "ssh/config.tmpl", mode = "template", permissions = "0600" }
```

`[dotfiles]` の一行は三つの部分からなる。キーが配置先（ファイルが使われる場所）、`source` が原本、`mode` が作り方である。相対パスの `source` はその `mise.toml` のあるディレクトリから解決される。

| `mode` | 作り方 | 向いているもの |
|---|---|---|
| `symlink` | 原本へのシンボリックリンクを張る。`mode` を省いたときの既定 | 自分だけが編集するファイルやディレクトリ |
| `symlink-each` | ディレクトリをたどり、中のファイル一つずつにリンクを張る | ホームディレクトリのように、ほかのファイルも置かれる場所 |
| `copy` | 原本をコピーする | アプリケーションが書き換えるファイル。リンクをたどらないプログラムが読むファイル |
| `template` | 原本をテンプレートとして処理した結果を書く | マシンごとに内容が変わるファイル |

三つめの原本はテンプレートである。

```console
$ cat ssh/config.tmpl
Host *
  User {{ env.USER }}
  IdentityFile ~/.ssh/id_ed25519_{{ os() }}
```

## 信頼して、確かめて、適用する

リポジトリの `mise.toml` はプロジェクトの設定である。`[dotfiles]` は信頼の要る項目なので、先に `mise trust` を実行する。信頼していないと、`mise dot apply` は `Config files in ~/src/dotfiles/mise.toml are not trusted.` というエラーで止まる。

```console
$ mise trust
mise trusted ~/src/dotfiles
```

`--dry-run` は、何が行われるかを、シェルのコマンドの形で表示する。

```console
$ mise dot apply --dry-run
cp ~/src/dotfiles/git/aliases ~/.config/git/aliases
ln -sf ~/src/dotfiles/nvim ~/.config/nvim
render ~/src/dotfiles/ssh/config.tmpl -> ~/.ssh/config (if changed)
```

問題がなければ、適用する。

```console
$ mise dot apply
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/src/dotfiles/nvim
mise files: rendered ~/src/dotfiles/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
```

三つの配置先がそれぞれの方法で作られた。

```console
$ ls -l ~/.config/nvim | cut -d" " -f9-
21:29 /home/alice/.config/nvim -> /home/alice/src/dotfiles/nvim
$ cat ~/.ssh/config
Host *
  User alice
  IdentityFile ~/.ssh/id_ed25519_linux
$ stat -c "%a %n" ~/.ssh/config
600 /home/alice/.ssh/config
```

テンプレートの `env.USER` と `os()` が値に置き換わり、`permissions` のとおり、パーミッションが 600 になっている。

`mise dot status --verbose` は、宣言ごとの状態を一覧する。

```console
$ mise dot status --verbose | head -5
~/.bashrc              track                                     ~/.config/mise/config.toml  tracked
~/.config/git/aliases  copy      ~/src/dotfiles/git/aliases      ~/src/dotfiles/mise.toml    applied
~/.config/nvim         symlink   ~/src/dotfiles/nvim             ~/src/dotfiles/mise.toml    applied
~/.ssh/config          template  ~/src/dotfiles/ssh/config.tmpl  ~/src/dotfiles/mise.toml    applied

```

前の節で追跡した `~/.bashrc` と、いま配置した三つが、一つの表に並んでいる。四列めは、その宣言が書かれているファイルである。

`mise dot apply` は、配置先と原本を比べて、違うものだけを書く。もう一度実行しても、何も変わらない。

```console
$ mise dot apply
mise files: all files are applied
```

## 原本を変えたとき

リンクを張ったもの（`nvim`）は、原本を編集すれば、そのまま配置先に反映される。コピーとテンプレートは、もう一度適用する必要がある。`git/aliases` にエイリアスを足してみる。

```console
$ echo "	co = checkout" >> git/aliases
$ mise dot diff
dotfile differs: ~/.config/git/aliases
  content differs: ~/src/dotfiles/git/aliases -> ~/.config/git/aliases
--- ~/.config/git/aliases (current)
+++ ~/src/dotfiles/git/aliases (desired)
@@ -1,3 +1,4 @@
 [alias]
 	st = status
 	lg = log --oneline --graph
+	co = checkout
```

`mise dot diff` は、適用したら何が変わるかを見せる。`(current)` がいまの配置先、`(desired)` が原本である。

既にあるファイルを上書きするので、mise は確認を求める。端末のない場所では確認に答えられないのでエラーになり、`--yes` が必要になる。

```console
$ mise dot apply
mise ERROR files: applying would overwrite ~/.config/git/aliases and nothing keeps the current content, but there was nobody to ask; run `mise dot diff` to review it, then pass --yes to proceed non-interactively
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
$ mise dot apply --yes
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: applied ~/.config/git/aliases
```

エラーの `nothing keeps the current content` は、上書きされる内容がどこにも残らない、という意味である。配置先のファイルを追跡していれば、上書きの前の内容がチェックポイントに残り、`mise dot undo` で戻せる。その場合は、確認なしで適用される。

## 配置先を直接編集してしまったとき

コピーしたファイルは普通のファイルなので、うっかり配置先のほうを編集してしまうことがある。アプリケーションが自分の設定ファイルを書き換えることもある。

```console
$ echo "	sw = switch" >> ~/.config/git/aliases
$ mise dot status | head -3
✓ 3 entries up to date (`--verbose` lists them all)
~/.config/git/aliases  copy  ~/src/dotfiles/git/aliases  ~/src/dotfiles/mise.toml  differs (content differs)

```

状態が `differs` になった。ここで `mise dot apply` を実行すると、原本で上書きされ、配置先での編集は失われる。mise はそれを警告する。

```console
$ mise dot apply
mise WARN  files: ~/.config/git/aliases was edited since mise last wrote it; applying overwrites the edit. Move it into ~/src/dotfiles/git/aliases to keep it
mise ERROR files: applying would overwrite ~/.config/git/aliases and nothing keeps the current content, but there was nobody to ask; run `mise dot diff` to review it, then pass --yes to proceed non-interactively
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

編集を残したいときは、`mise dot add` で、配置先の内容を原本に取り込む。

```console
$ mise dot add ~/.config/git/aliases
mise dotfiles: copied ~/.config/git/aliases to ~/src/dotfiles/git/aliases
mise dotfiles: updated ~/.config/git/aliases
mise files: all files are applied
$ cat git/aliases
[alias]
	st = status
	lg = log --oneline --graph
	co = checkout
	sw = switch
```

**`mise dot add` は、配置先の内容で原本を置き換える。** 原本にだけある変更が残っていると、それは失われる。先に `mise dot diff` で、両方の違いを確かめておく。

`mise dot add` は、まだ宣言していないファイルにも使える。その場合は、ファイルを dotfiles のディレクトリに移し、元の場所にリンクを張り、宣言を書き足す。既存の設定ファイルを一つずつリポジトリに取り込むときの入り口になる。テンプレートの配置先には使えない。処理した結果で、テンプレートの式を上書きしてしまうためである。

## 宣言が読まれる場所

`~/src/dotfiles/mise.toml` の `[dotfiles]` はプロジェクトの設定なので、そのディレクトリの中でしか読まれない。

```console
$ cd ~ && mise dot status | head -2
✓ 1 entry up to date (`--verbose` lists them)

$ mise -C ~/src/dotfiles dot status | head -2
✓ 4 entries up to date (`--verbose` lists them)

```

ホームディレクトリでは、グローバル設定の追跡の宣言だけが見えている。別の場所から操作するときは、`-C` でディレクトリを指定する。

どこからでも適用できるようにしたければ、宣言をグローバル設定に書く。その場合、`source` は `~/src/dotfiles/git/aliases` のように、ホームディレクトリからのパスで書く。

## 配置をやめる

`mise dot unapply` は、配置したファイルを消す。追跡しているファイルは対象にならない。`--dry-run` で、何が消えるかを先に確かめられる。使い方は次の[「`line` / `block`: ファイルの一部だけを書き換える」](edits.md)の最後で見る。
