# `--from` / `--adopt`: リポジトリからマシンを作る

ここまでは、設定ファイルが手元にあるマシンで `mise bootstrap` を実行してきた。新しいマシンには、その設定ファイルがない。設定を先に取ってくる必要がある。`mise bootstrap` は、リポジトリの URL を受け取り、取得と適用を続けて行える。

渡し方は二つあり、取得したリポジトリが、そのマシンで何になるかが違う。

![--from はリポジトリを取得して一度適用する。--adopt はリポジトリの内容を、そのマシン自身の設定にする](../images/from-vs-adopt.svg)

| オプション | リポジトリの中身 | 取得したものの置き場所 | そのあと |
|---|---|---|---|
| `--from <URL>` | `mise.toml` と、それが使うファイル（bootstrap のプロジェクト） | `~/.local/share/mise/bootstrap-repo` | グローバル設定は変わらない。`--update` を付けてもう一度実行すれば、新しいコミットを適用できる |
| `--adopt <URL>` | グローバル設定そのもの（`config.toml` など） | `~/.config/mise` に Git のチェックアウトとして置く | 以後、すべての mise のコマンドがそれを読む |
| `--adopt <URL>` | セットアップリポジトリ（`mise dot origin set` で作ったもの） | mise の履歴の置き場所。ファイルはそれぞれの場所に戻される | 以後、同期でやり取りする |

`--adopt` は、リポジトリに `.mise-history/format.toml` があるかどうかで、セットアップリポジトリかどうかを見分ける。

## `--from`: 設定を借りて適用する

`--from` は、自分の設定にはしないが、適用はしたい、というリポジトリに使う。チームが管理している、開発用のマシンのセットアップが典型である。

ここでは、`desktop` に、[「`mise dot apply`: リポジトリから配る」](../dotfiles/deploy.md)で作った dotfiles のリポジトリを適用する。このリポジトリは `mise.toml` に `[dotfiles]` を持つので、そのまま bootstrap のプロジェクトとして使える。

まだ取得していない状態の `--dry-run` は、クローンのコマンドを表示して終わる。取得するまで、適用する設定が分からないためである。

```console
$ mise bootstrap --from /srv/git/dotfiles.git --dry-run
Would run: git clone /srv/git/dotfiles.git ~/.local/share/mise/bootstrap-repo
```

`--only dotfiles` を付けて、dotfiles の部分だけを適用する。

```console
$ mise bootstrap --from /srv/git/dotfiles.git --only dotfiles
Cloning into '/home/alice/.local/share/mise/bootstrap-repo'...
done.
mise bootstrap: dotfiles
mise files: copied ~/.local/share/mise/bootstrap-repo/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/.local/share/mise/bootstrap-repo/nvim
mise files: rendered ~/.local/share/mise/bootstrap-repo/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
mise bootstrap: dotfile edits
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
```

（`config.local.toml` についての知らせの行は省いた。）

リポジトリは `~/.local/share/mise/bootstrap-repo` にクローンされ、そこを原本として dotfiles が配置された。シンボリックリンクはそのチェックアウトを指している。

```console
$ ls ~/.local/share/mise/bootstrap-repo
git
mise.toml
nvim
ssh
$ ls -l ~/.config/nvim | cut -d" " -f9-
21:30 /home/alice/.config/nvim -> /home/alice/.local/share/mise/bootstrap-repo/nvim
```

`mise bootstrap` は、渡されたリポジトリの設定を、その実行のあいだ信頼する。`mise trust` を先に実行する必要はない。その分、実行の前に、リポジトリの中身を読んでおく。

リポジトリに新しいコミットが入ったら、`--update` を付けて、もう一度実行する。

```console
$ mise bootstrap --from /srv/git/dotfiles.git --only dotfiles --update
Already up to date.
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: dotfile edits
mise edits: all edits are applied
```

ブランチやタグを指定するときは、URL に `?ref=` を付ける（`'https://github.com/acme/workstation.git?ref=v1'`）。

`--from` で適用しているあいだも、そのマシンのグローバル設定は読み込まれる。グローバル設定に `[bootstrap.packages]` があれば、それも一緒に適用される。

## `--adopt`: 設定を自分のものにする

`--adopt` は、そのリポジトリを、このマシン自身の設定にする。自分の設定を、自分のマシンのあいだで持ち回るときに使う。

セットアップリポジトリを渡したときの動きは、[「`mise dot origin` / `mise dot sync`: マシン間で共有する」](../dotfiles/sync.md)で `desktop` に対して行ったとおりである。

1. リポジトリを取得し、履歴の置き場所に入れる
2. 追跡されていたファイルを、それぞれの場所に戻す
3. そのリポジトリを、以後の同期の相手として覚える
4. 戻された設定で、`mise bootstrap` を実行する

`desktop` では、二番めで `~/.bashrc` の内容が食い違い、四番めまで進まなかった。食い違いを解いたあとに `mise bootstrap` を実行すれば、続きが行われる。

GitHub のリポジトリは `mise bootstrap --adopt alice/setup` のように、`オーナー/リポジトリ` の形で渡せる。

次のページ[「新しいマシンを一から用意する」](../recipes/new-machine.md)で、何も入っていないマシンに対して、`--adopt` を最後まで通して実行する。

## 新しいマシンに Git がないとき

リポジトリを取得するには、`git` が必要になる。SSH の URL なら `ssh` も要る。新しいマシンにこれらがなければ、mise はそのマシンのパッケージマネージャーでインストールしてよいかを尋ねる。`--yes` を付ければ、尋ねずにインストールする。リポジトリの `[bootstrap.packages]` に `git` を書いておいても、この場面には間に合わない。リポジトリを取得しなければ、その宣言を読めないためである。
