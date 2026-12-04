# リポジトリ、フック、`bootstrap` タスク

パッケージとツールがそろっても、マシンはまだ空である。作業するリポジトリがなく、dotfiles も置かれていない。リポジトリのクローンは宣言で書ける。クローンしたあとに dotfiles を配る、といった続きの手順には、フックとタスクを使う。

## `[bootstrap.repos]`: クローンしておくリポジトリ

グローバル設定に、二つのリポジトリを宣言する。

```toml
[bootstrap.repos]
"~/src/dotfiles" = { url = "/srv/git/dotfiles.git" }
"~/src/hello" = { url = "/srv/git/hello.git" }
```

キーがクローン先、`url` が取得元である。`ref` でブランチやタグを指定することもできる。例の URL はこれまでと同じく、同じマシンの bare リポジトリである。

`laptop` には、`~/src/dotfiles` が既にある。

```console
$ mise bootstrap repos status
~/src/dotfiles  /srv/git/dotfiles.git     current
~/src/hello     /srv/git/hello.git        missing
```

mise は、クローン先がないリポジトリだけをクローンする。既にあるチェックアウトには触れない。新しいコミットを取り込みたいときは、`mise bootstrap --update` を実行する。チェックアウトに、コミットしていない変更があると、mise は失敗として報告し、変更を上書きしない。

## `[bootstrap.hooks]`: 決まった時点でコマンドを実行する

リポジトリをクローンしたあとに、やりたいことがある。`~/src/dotfiles` の `mise.toml` には、[「`mise dot apply`: リポジトリから配る」](../dotfiles/deploy.md)で書いた配置の宣言がある。新しいマシンではクローンした直後に、それを適用したい。

```toml
[bootstrap.hooks]
post-repos = "mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes"
```

`post-repos` は、リポジトリの部分が終わった直後に実行されるフックである。クローンしたばかりのリポジトリを信頼し、その中の `[dotfiles]` を適用している。

フックを置ける時点は次のとおりである。

| フック | 実行される時点 |
|---|---|
| `pre-packages`、`post-packages` | パッケージの前後 |
| `pre-repos`、`post-repos` | リポジトリの前後 |
| `pre-dotfiles`、`post-dotfiles` | dotfiles の前後 |
| `pre-tools`、`post-tools` | ツールの前後 |
| `final` | すべての最後 |

このほかに、macOS の設定の前後（`pre-defaults`、`post-defaults`）と、ログインシェルの変更の前後（`pre-user`、`post-user`）がある。値にはコマンドの文字列のほかに、コマンドの配列も書ける。

## 適用する

リポジトリの部分だけを、`--dry-run` で確かめる。

```console
$ mise bootstrap --only repos --dry-run
mise bootstrap: repos
mise repos: 1 repo(s) already current
git clone /srv/git/hello.git /home/alice/src/hello
mise bootstrap: post-repos hooks
sh -o errexit -c 'mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes'
```

フックは実行される代わりに、コマンドが表示される。`--only repos` で部分を選んだとき、その部分のフックも一緒に実行されることが分かる。

```console
$ mise bootstrap --only repos
mise bootstrap: repos
mise repos: 1 repo(s) already current
Cloning into '/home/alice/src/hello'...
done.
mise repos: applied ~/src/hello
mise bootstrap: post-repos hooks
mise $ mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes
mise trusted ~/src/dotfiles
mise files: all files are applied
mise edits: all edits are applied
$ ls ~/src
dotfiles
hello
```

（`config.local.toml` についての知らせの二行は省いた。）

`~/src/hello` がクローンされ、フックが実行された。`laptop` では dotfiles は適用済みなので、フックは何も変えていない。

**フックは `mise bootstrap` のたびに実行される。** 宣言と違って、状態を比べて飛ばすことができないためである。フックには何度実行しても同じ結果になるコマンドを書く。上のフックは、`mise dot apply` が違うものだけを書くので、この条件を満たしている。

フックは mise 自身の環境で実行される。`[tools]` のツールは `PATH` にないので、ツールを使うコマンドは `mise exec -- node --version` のように `mise exec` を通す。

## `bootstrap` タスク: 残りの手順

`[tasks.bootstrap]` という名前のタスクがあれば、`mise bootstrap` は、ほかのすべての部分のあとに、それを実行する。ふつうのタスクなので、`[tools]` のツールが使える。

```toml
[tasks.bootstrap]
run = "node --version"
```

本書の例は確認のための一行だけだが、実際には、宣言では書けない手順を置く。`~/.ssh` のディレクトリを正しいパーミッションで作る、認証の状態を確かめる、開発用のデータベースに初期データを入れる、といったものである。

宣言、フック、タスクの使い分けは、次のように考えるとよい。

| 手段 | 向いているもの |
|---|---|
| 宣言（`[bootstrap.packages]` など） | mise が状態を調べて、合わせられるもの。まずこれを使う |
| フック | 特定の部分の直前か直後に、実行しなければならないコマンド |
| `bootstrap` タスク | 順番を問わない残りの手順。ツールを使うもの |

タスクもフックと同じく毎回実行される。一度だけ行いたい手順はタスクの中で、済んでいるかどうかを自分で確かめる。

## 全体の状態

ここまでの宣言をすべて書いたグローバル設定は、次のようになった。

```toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }

[tools]
node = "24"

[bootstrap.mise_shell_activate]
bash = true

[tasks.bootstrap]
run = "node --version"

[bootstrap.packages]
"apt:tmux" = "latest"
"apt:jq" = "latest"
"apt:tree" = "latest"

[bootstrap.repos]
"~/src/dotfiles" = { url = "/srv/git/dotfiles.git" }
"~/src/hello" = { url = "/srv/git/hello.git" }

[bootstrap.hooks]
post-repos = "mise trust ~/src/dotfiles && mise -C ~/src/dotfiles dot apply --yes"
```

`mise bootstrap status` は、そのすべてが満たされていることを示す。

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

この設定は `~/.config/mise` を追跡の対象にしていて、このファイル自身もその中にあるので、履歴に入る。保存して、オリジンに送っておく。

```console
$ mise dot save
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
mise history: nothing changed since the latest checkpoint
$ mise dot sync
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise history: published f809363
```

`mise dot save` が保存するものはなかった。`mise bootstrap` を実行するたびに、設定ファイルの変更がチェックポイントに記録されていたためである。`mise dot sync` が、それをまとめて送った。

これで、このマシンのあり方がセットアップリポジトリに入った。次の節ではそれを使って別のマシンを作る。
