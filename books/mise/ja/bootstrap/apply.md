# `mise bootstrap`: 宣言して適用する

最初の宣言は、小さく始める。シェルへの組み込み、ツールを一つ、最後に確認のためのタスクを一つである。[「基本的な使い方」](../basics/README.md)の章では、`~/.bashrc` に `mise activate` の行を自分で書いた。それを、mise に書かせる。

## 宣言を書く

`laptop` のグローバル設定に、三つのセクションを足す。

```console
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
"~/.config/mise" = { mode = "track" }

[tools]
node = "24"

[bootstrap.mise_shell_activate]
bash = true

[tasks.bootstrap]
run = "node --version"
```

`[bootstrap.mise_shell_activate]` の `bash = true` は bash の二つの設定ファイルに、mise を組み込む行を書く、という宣言である。zsh なら `zsh = true`、fish なら `fish = "auto"` と書く。

## `mise bootstrap status`: いまの状態と比べる

```console
$ mise bootstrap status
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  missing
shell     bashrc          bash ~/.bashrc activate     missing
tools     node@24         24.22.3                     missing
```

`status` は、宣言の一つひとつについて、マシンがその状態になっているかを表示する。シェルの設定の二つと、Node.js が `missing` である。

## `--dry-run`: 何が行われるかを見る

```console
$ mise bootstrap --dry-run
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
edit ~/.bash_profile (block:activate)
edit ~/.bashrc (block:activate)
mise bootstrap: tools
mise node@24.22.3  ⇢ would install
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
```

`mise bootstrap:` で始まる行が部分の区切りである。dotfiles は変えるところがなく、シェルの設定は二つのファイルを編集し、ツールは Node.js をインストールする。最後の `bootstrap` タスクは実行される代わりに、コマンドが表示されている。

## 適用する

```console
$ mise bootstrap
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: applied ~/.bash_profile (block:activate), ~/.bashrc (block:activate)
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  3.6s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 3.6s
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
```

（インストールの途中経過の二行は省いた。最初と最後の行は、[「`mise dot origin` / `mise dot sync`: マシン間で共有する」](../dotfiles/sync.md)で説明した、`config.local.toml` が共有の対象から外れているという知らせである。）

`status` が、すべて満たされたことを示す。

```console
$ mise bootstrap status
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
```

## シェルの設定に書かれたもの

```console
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
alias gd='git diff'
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash)"
# <<< mise:activate <<<
$ cat ~/.bash_profile
# >>> mise:activate >>> managed by mise — do not edit between markers
eval "$(mise activate bash --shims)"
# <<< mise:activate <<<
```

[「`line` / `block`: ファイルの一部だけを書き換える」](../dotfiles/edits.md)で見たのと同じ、目印で囲んだブロックが足された。元の内容は残っている。

二つのファイルで、書かれた行が違う。対話的なシェルが読む `~/.bashrc` にはアクティベーションが、ログインシェルが読む `~/.bash_profile` には shim が書かれた。エディターのようなプログラムは、ログインシェルの設定から環境を受け継ぐので、そこには shim を置く。[「shim: エディターやスクリプトから使う」](../shell/shims.md)で説明した組み合わせを、mise が書いてくれたことになる。

新しいシェルを開くと、組み込みが働いている。

```console
$ node --version
v24.22.3
$ mise doctor | head -3
version: 2026.11.14 linux-x64 (2026-11-24)
activated: yes
shims_on_path: yes
```

**書かれた行は `mise` を名前で呼んでいる。** シェルの設定ファイルが読まれる時点で、`mise` が `PATH` になければ、組み込みは失敗する。インストールスクリプトで `~/.local/bin` に入れた場合は、その行より前で `~/.local/bin` を `PATH` に足しておく必要がある。Ubuntu の既定の `~/.profile` のように、`~/.local/bin` を `PATH` に足す設定が既にあれば、それで足りる。

また、bash のログインシェルは `~/.bash_profile` を読むが、`~/.bashrc` は読まない。`~/.bash_profile` が `~/.bashrc` を読み込むようになっていなければ、対話的なログインシェルでは、shim だけが有効になる。

## 何度実行してもよい

もう一度実行すると、変えるものがないので、何も変わらない。

```console
$ mise bootstrap
mise history: 1 files omitted from capture; `mise dot paths` lists them
mise bootstrap: dotfiles
mise files: all files are applied
mise bootstrap: shell activation
mise edits: all edits are applied
mise bootstrap: tools
mise by @jdx – installing 1 tool
mise ⇢ node@24  2ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 2ms
mise all tools are installed
mise bootstrap: running `bootstrap` task
[bootstrap] $ node --version
v24.22.3
mise WARN  history: omitted: ~/.config/mise/config.local.toml (machine-local configuration)
```

ただし、`bootstrap` タスクは毎回実行されている。宣言のある部分は状態を比べられるが、タスクとフックはコマンドなので、比べようがないためである。

`mise bootstrap` は、途中で失敗しても、それまでの変更を巻き戻さない。失敗の原因を直して、もう一度実行する。済んだ部分は飛ばされる。

## 追跡中のファイルへの変更は取り消せる

`~/.bashrc` は追跡しているので、`mise bootstrap` は、書き換える前と後に、チェックポイントを記録している。書かれたブロックが気に入らなければ、`mise dot undo` で、`mise bootstrap` が追跡中のファイルに行った変更を取り消せる。

## `--only` / `--skip`: 実行する部分を選ぶ

設定の一部だけを変えたときは、その部分だけを適用できる。

```console
$ mise bootstrap --only tools --dry-run
mise bootstrap: tools
mise all tools are installed
```

`--only` は、名前を挙げた部分だけを実行する。反対に、`--skip` は、名前を挙げた部分を除いて実行する（`mise bootstrap --skip task`）。名前はカンマで区切って複数書ける。二つを同時には使えない。部分の名前は、`packages`、`repos`、`dotfiles`、`mise-shell-activate`、`tools`、`task` などで、間違った名前を渡すと、使える名前の一覧が表示される。

## CI で状態を確かめる

`mise bootstrap status --missing` は、宣言と違うところがあると、終了コード 1 で終わる。出力は `status` と同じである。

```console
$ mise bootstrap status --missing; echo "exit=$?"
dotfiles  ~/.bashrc       track                       tracked
dotfiles  ~/.config/mise  track                       tracked
shell     bash_profile    bash ~/.bash_profile shims  applied
shell     bashrc          bash ~/.bashrc activate     applied
tools     node@24         24.22.3                     installed
exit=0
```
