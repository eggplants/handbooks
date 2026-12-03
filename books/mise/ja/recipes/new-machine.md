# 新しいマシンを一から用意する

新しいマシンが届いた。OS のインストールは済んだが、エディターの設定も、いつものコマンドも、作業するリポジトリもない。前のマシンではセットアップリポジトリに、追跡しているファイルと `[bootstrap]` の宣言を送ってある。これを使って、二つのコマンドで元の環境を再現する。

このレシピは[「dotfiles」](../dotfiles/README.md)と[「bootstrap」](../bootstrap/README.md)の章で `laptop` に作った設定を前提にしている。新しいマシンの名前は `newbox` で、OS は同じ Ubuntu 24.04 である。`git`、`curl`、`sudo` は入っている。

## `mise` を入れる

```console
$ curl -fsSL https://mise.run | MISE_VERSION=v2026.11.14 sh
$ mise --version
2026.11.14 linux-x64 (2026-11-24)
```

ここでは、本書の対象バージョンに合わせるために `MISE_VERSION` を渡した。渡さなければ、最新の安定版が入る。インストールスクリプトは `~/.local/bin/mise` に実行ファイルを置く。`~/.local/bin` が `PATH` に入っていなければ、このシェルのあいだだけ足しておく（`export PATH="$HOME/.local/bin:$PATH"`）。

プライベートリポジトリを使うなら、ここで、そのホストへの認証を済ませる。SSH の鍵を置くか、GitHub なら `mise exec gh@latest -- gh auth login` で、`gh` を設定に書かずに一度だけ使える。

## 何が行われるかを確かめる

`--adopt` にセットアップリポジトリを渡し、`--dry-run` を付ける。新しいマシンにも初期の `~/.bashrc` があるので、リポジトリのものを採ると決めて、`--take-remote-all` も付ける。

```console
$ mise bootstrap --adopt /srv/git/setup.git --take-remote-all --dry-run
```

出力は三つの部分からなる。最初に、同期のしかたについての説明が出る。続いて、戻されるファイルの一覧が出る。

```console
Path                        Action  Group
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
Dry run: nothing was changed.
```

最後に、戻される設定で `mise bootstrap` を実行したら何が起こるかが出る。

```console
mise bootstrap: system packages
sudo env DEBIAN_FRONTEND=noninteractive apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq tree
mise bootstrap: repos
git clone /srv/git/dotfiles.git /home/alice/src/dotfiles
git clone /srv/git/hello.git /home/alice/src/hello
mise bootstrap: post-repos hooks
sh -o errexit -c 'mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes'
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
edit ~/.bash_profile (block:activate)
edit ~/.bashrc (block:activate)
mise bootstrap: tools
mise node@24.22.3  ⇢ would install
mise hint 3 system package(s) from [bootstrap.packages] are missing. Install them with mise bootstrap packages apply
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
```

`laptop` で宣言したものが[「bootstrap」](../bootstrap/README.md)の章で見た順番どおりに並んでいる。パッケージが三つ、リポジトリが二つ、フック、シェルの設定、Node.js、最後に `bootstrap` タスクである。

## 適用する

`--dry-run` を外し、確認を省く `--yes` を付けて実行する。

```console
$ mise bootstrap --adopt /srv/git/setup.git --take-remote-all --yes
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
Wrote 2 file(s) from /srv/git/setup.git.
mise bootstrap: system packages
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get update
Reading package lists...
mise $ sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y -- tmux jq tree
Reading package lists...
Building dependency tree...
Reading state information...
The following additional packages will be installed:
  libevent-core-2.1-7t64 libjq1 libonig5 libutempter0
The following NEW packages will be installed:
  jq libevent-core-2.1-7t64 libjq1 libonig5 libutempter0 tmux tree
0 upgraded, 7 newly installed, 0 to remove and 7 not upgraded.
mise apt: installed tmux, jq, tree
mise bootstrap: repos
Cloning into '/home/alice/src/dotfiles'...
done.
Cloning into '/home/alice/src/hello'...
done.
mise repos: applied ~/src/dotfiles, ~/src/hello
mise bootstrap: post-repos hooks
mise $ mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes
mise trusted ~/src/dotfiles
mise files: copied ~/src/dotfiles/git/aliases to ~/.config/git/aliases
mise files: created symlink ~/.config/nvim -> ~/src/dotfiles/nvim
mise files: rendered ~/src/dotfiles/ssh/config.tmpl to ~/.ssh/config
mise files: applied ~/.config/git/aliases, ~/.config/nvim, ~/.ssh/config
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: applied ~/.bash_profile (block:activate)
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  3.9s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 3.9s
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
```

（冒頭の同期についての説明、`apt-get` のダウンロードと展開の行、インストールの途中経過、`config.local.toml` についての知らせは省いた。）

上から順に、次のことが起きた。

1. 追跡していた二つのファイルが戻された。`config.toml` には、`laptop` で書いた宣言がすべて入っている。
2. その宣言のとおり、パッケージが三つインストールされた。
3. リポジトリが二つクローンされた。
4. `post-repos` のフックがクローンした dotfiles のリポジトリを信頼し、その中の配置を適用した。
5. シェルの設定が書かれた。`~/.bashrc` のブロックは戻されたファイルに既に入っていたので、書かれたのは `~/.bash_profile` だけである。
6. Node.js がインストールされ、`bootstrap` タスクが実行された。

## 確かめる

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

`laptop` の `status` と同じ内容である。`~/.bashrc` には、`laptop` と `desktop` で足したエイリアスが入っている。

```console
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
alias gd='git diff'
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash)"
# <<< mise:activate <<<
```

新しいシェルを開けば、ツールもパッケージも使える。

```console
$ node --version
v24.22.3
$ tmux -V
tmux 3.4
```

このマシンも、セットアップリポジトリにつながっている。ここで `~/.bashrc` を編集して保存すれば、ほかのマシンに届く。

## このレシピが再現しないもの

二つのコマンドで戻るのは、宣言したものと、追跡したものだけである。

- 追跡していないファイルは戻らない。SSH の秘密鍵や、アプリケーションのデータは、別の方法で移す。名前が認証情報らしいファイルは、追跡しているディレクトリの中にあっても、自動で対象から外されている。
- `apt install` を直接実行して入れたパッケージは、宣言にないので入らない。前のマシンで `mise bootstrap packages use` を使っていれば、宣言に残っている。
- プライベートリポジトリの認証は、`mise bootstrap` の前に済ませておく必要がある。
- OS が違うマシンでは、`apt:` のパッケージは飛ばされる。[「`[bootstrap.packages]`: OS のパッケージを入れる」](../bootstrap/packages.md)の方法で、OS ごとの宣言を足しておく。

うまくいかなかったときは、原因を直して、`mise bootstrap` をもう一度実行する。済んだ部分は飛ばされる。
