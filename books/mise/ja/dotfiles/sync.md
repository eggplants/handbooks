# `mise dot origin` / `mise dot sync`: マシン間で共有する

追跡の履歴はそのマシンの中にしかない。ディスクが壊れれば失われ、二台めのマシンには届かない。履歴を Git のリポジトリに送っておけば、バックアップになり、ほかのマシンと同じ設定を使えるようになる。mise はこの共有先のリポジトリをオリジン（origin）と呼び、追跡しているファイルを載せたそのリポジトリをセットアップリポジトリと呼んでいる。

![laptop と desktop が、セットアップリポジトリを介して、追跡しているファイルの履歴をやり取りする](../images/dotfiles-sync.svg)

## つなぐ前に

オリジンには空のプライベートリポジトリを用意する。例では GitHub のリポジトリの代わりに、`/srv/git/setup.git` に置いた bare リポジトリを使う。実際には、`git@github.com:alice/setup.git` のような URL になる。

**つないだ時点で、これまでに保存したすべてのチェックポイントが送られる。** いまのファイルから消した秘密の値も、過去のチェックポイントに残っていれば、一緒に送られる。つなぐ前に、何を追跡してきたかを見直す。

## `mise` の設定も追跡する

二台めのマシンには `~/.bashrc` だけでなく、「何を追跡しているか」という宣言そのものも届いてほしい。宣言はグローバル設定に書かれているので、設定ディレクトリも追跡する。

```console
$ mise dot track ~/.config/mise
mise history: saved baseline checkpoint 24
mise dotfiles: tracking ~/.config/mise (1 file, 44 B; declared in ~/.config/mise/config.toml)
```

（三行めの、保存の方法を知らせるメッセージは省いた。）

チェックポイントの番号が 24 まで進んでいるのは、前の二つの節の `mise dot apply` が実行のたびに、追跡中のファイルのチェックポイントを前後に記録したためである。

ディレクトリごと追跡しておくと、あとで足す `conf.d/` のファイルなども一緒に共有される。名前が `.local.toml` で終わるファイルは、追跡しているディレクトリの中にあっても共有されない。マシンごとに違う設定は `config.local.toml` に書けばよい。

## オリジンにつなぐ

```console
$ mise dot origin set /srv/git/setup.git --sync sync
Every committed tracked-file version is eligible for origin synchronization.
Setup repository: /srv/git/setup.git (branch main)
Sync mode sync: the watcher publishes saved commits and fetches periodically. Any conflict pauses publication and incoming application for the entire setup; local commits and fetching continue. Incoming changes are preflighted together and applied with a protective checkpoint and recovery journal. Applying never runs `mise bootstrap` or renders templates. Run `mise bootstrap` when the new declarations need to be applied.
The repository is empty: the first publication creates `main` with the mise marker.
Tracked files in the current commit:
  configuration: 1 file(s)
  tracked (home): 1 file(s)
All committed versions of explicitly tracked files are eligible for synchronization. Untracking does not erase earlier versions.
mise history: connected /srv/git/setup.git (sync); [history.origin] written to ~/.config/mise/config.local.toml
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published 590636e
```

mise は、何が送られるかを説明してから接続し、最初の同期を行った。最後の行が履歴を送ったことを表している。

オリジンの場所は `config.local.toml` に書かれる。

```console
$ cat ~/.config/mise/config.local.toml
[history.origin]
url = "/srv/git/setup.git"
branch = "main"
```

このファイルは `.local.toml` で終わるので、共有されない。出力の `1 files omitted from capture` は、このファイルが対象から外れたことを知らせている。これ以降、追跡中のファイルに触れるコマンドを実行するたびに、同じ知らせが出る。

リポジトリの中を見ると、ファイルが二つのディレクトリに分かれて入っている。

```console
$ git -C /srv/git/setup.git ls-tree -r --name-only main
.mise-history/format.toml
.mise-history/manifest.json
config/config.toml
home/.bashrc
```

`home/` がホームディレクトリのファイル、`config/` が mise の設定ディレクトリのファイルである。`.mise-history/` は、このリポジトリがセットアップリポジトリであることを示す目印になっている。

## 同期のモード

`--sync` には、三つのモードがある。

| モード | 動き |
|---|---|
| `sync` | ウォッチャーが、保存したチェックポイントを自動で送り、ほかのマシンからの変更を自動で取り込む |
| `manual` | 保存は手元だけで行う。`mise dot sync` と `mise dot pull` を実行したときだけ、やり取りする |
| `fetch-only` | ほかのマシンからの変更を取得するが、こちらからは送らない。取り込むのは `mise dot pull` を実行したとき |

`sync` の自動のやり取りは、ウォッチャーが行う。ウォッチャーが動いていなければ、モードが `sync` でも、`mise dot sync` を自分で実行する必要がある。この章の例はその状態である。

`--sync` を付けずに端末で実行すると、自動の共有を有効にするかを尋ねられる。`sync` は、オリジンからの変更で手元のファイルが書き換わることを意味するためである。

## 二台めのマシンで取り込む

`desktop` という二台めのマシンに移る。mise は入れてあり、`~/.bashrc` は初期の二行のままである。`mise bootstrap` に `--adopt` を付けて、セットアップリポジトリを渡す。

```console
$ mise bootstrap --adopt /srv/git/setup.git
```

このコマンドはリポジトリを取得し、追跡されていたファイルをそれぞれの場所に戻そうとする。しかし、ここでは止まる。出力の最後は次のエラーになる。

```console
mise ERROR the setup from /srv/git/setup.git is paused; nothing was bootstrapped. `mise dot status` lists the paths that need attention. Existing files that differ are kept until you decide: `mise dot pull --take-remote-all` chooses the repository's version for every conflict, or `mise dot pull --take-remote <path>` and `mise dot pull --keep-local <path>` decide one at a time. A path held for another reason, such as a directory where the repository has a file, says so in `mise dot status` and needs that fix instead. Then run `mise bootstrap`
```

`desktop` には、リポジトリのものと内容の違う `~/.bashrc` が既にある。mise は既存のファイルを黙って上書きしない。どちらを残すかが決まるまで、何も書かずに待つ。`mise dot status` の `Conflicts` の欄に、決める必要のあるファイルが並ぶ。

```console
Conflicts (1) ✗
  ✗ ~/.bashrc
    unsaved edits: save or discard them first
    inspect with `mise dot conflicts ~/.bashrc`; resolve with `mise dot pull --take-remote ~/.bashrc` or `mise dot pull --keep-local ~/.bashrc`
  Sharing is paused for the entire setup; local history continues.
```

`desktop` の `~/.bashrc` に残したいものはないので、すべてリポジトリのものを採る。

```console
$ mise dot pull --take-remote-all
~/.config/mise/config.toml  create  configuration
~/.bashrc                   write   home/.bashrc
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: configuration changed; declarations may differ from the applied setup: run `mise bootstrap --dry-run`
mise history: applied 2 incoming change(s)
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }
```

`laptop` の `~/.bashrc` と、追跡の宣言が届いた。mise は置き換える前の内容を保存しているので、`mise dot undo` で取り消せる。オリジンの場所も `desktop` の `config.local.toml` に書かれている。

```console
$ mise dot origin
/srv/git/setup.git (branch main) declared in ~/.config/mise/config.local.toml; mode sync
```

最初から決めておくなら、`mise bootstrap --adopt /srv/git/setup.git --take-remote-all` と一度に書ける。既存のファイルがないマシンでは、何も尋ねられずに書かれる。

## 変更を送り、受け取る

`desktop` でエイリアスを足し、保存して、送る。

```console
$ echo "alias gd='git diff'" >> ~/.bashrc
$ mise dot save
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: saved checkpoint 21: edited ~/.bashrc
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published 7bb6b72
```

`laptop` に戻って、`mise dot sync` を実行する。

```console
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: nothing new to publish
mise history: 1 incoming change(s) pending; `mise dot pull` applies them
```

`mise dot sync` は、送るものを送り、ほかのマシンからの変更を取得する。取得した変更は、まだファイルには書かれていない。書くのは `mise dot pull` である。

```console
$ mise dot pull
~/.bashrc  write  home/.bashrc
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: applied 1 incoming change(s)
$ tail -2 ~/.bashrc
alias gs='git status'
alias gd='git diff'
```

`desktop` で足したエイリアスが `laptop` に届いた。ウォッチャーを動かしていて、モードが `sync` なら、この `save`、`sync`、`pull` を、ウォッチャーが代わりに行う。

## 両方で同じファイルを変えたとき

二台のマシンが同じファイルの同じ部分を別々に変えると、衝突になる。mise は、どちらかを選んで上書きすることはしない。両方のバージョンを残したまま、共有を止める。止まっているあいだも、手元の保存は続く。

衝突は `mise dot status` に表示される。`mise dot conflicts <ファイル>` で、手元のバージョンとリポジトリのバージョンの差分を見られる。どちらを採るかは `mise dot pull` のオプションで決める。

| コマンド | 結果 |
|---|---|
| `mise dot pull --take-remote <ファイル>` | リポジトリのバージョンを採る |
| `mise dot pull --keep-local <ファイル>` | 手元の保存済みのバージョンを残し、それを送る |
| `mise dot pull --take-remote-all` | すべての衝突で、リポジトリのバージョンを採る |

両方の内容を合わせたいときは、差分を見ながらファイルを自分で編集し、`mise dot save` で保存してから、`--keep-local` を選ぶ。

## 共有されるもの、されないもの

共有されるのは、追跡しているファイルの履歴だけである。`mise dot pull` は、ファイルを書くが、それ以外のことはしない。

- 配置（`copy`、`symlink`、`template`）の原本は、追跡していなければ共有されない。前の節の `~/src/dotfiles` は自分で push した別のリポジトリである。
- グローバル設定に `[tools]` を足して共有しても、ほかのマシンでツールがインストールされるわけではない。届くのは設定ファイルで、インストールは `mise install` か `mise bootstrap` を実行したときに行われる。

設定ファイルが届いたあと、その内容にマシンを合わせるのが、次の章の[「bootstrap」](../bootstrap/README.md)である。
