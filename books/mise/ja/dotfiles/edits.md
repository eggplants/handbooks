# `line` / `block`: ファイルの一部だけを書き換える

ファイルを丸ごと管理できないことがある。`~/.config/git/config` には、`git config --global` が書き込む。`~/.profile` は、ディストリビューションが用意したものに、ほかのツールのインストーラーが行を足していく。こうしたファイルを原本で上書きすると、ほかの誰かが書いた内容を消してしまう。

そういうファイルには自分の持ち分だけを宣言する。

## 編集の宣言

`~/src/dotfiles/mise.toml` の `[dotfiles]` に、次を足す。

```toml
"~/.profile/editor" = { line = 'export EDITOR=nvim' }
"~/.config/git/config/aliases" = { block = '''
[include]
	path = aliases
''' }
```

キーは対象のファイルのパスに、編集の名前を続けたものである。`"~/.profile/editor"` は、`~/.profile` に対する `editor` という名前の編集を表す。名前は一つのファイルに複数の編集を置いたときに、互いを区別するために使われる。

適用の前の `~/.config/git/config` は次の内容である。`git config --global` が書いたものだ。

```console
$ cat ~/.config/git/config
[user]
	name = alice
	email = alice@example.com
[init]
	defaultBranch = main
[safe]
	directory = *
```

`--dry-run` で確かめてから、適用する。

```console
$ mise dot apply --dry-run
render ~/src/dotfiles/ssh/config.tmpl -> ~/.ssh/config (if changed)
edit ~/.profile (line:editor)
edit ~/.config/git/config (block:aliases)
$ mise dot apply
mise files: all files are applied
mise edits: applied ~/.profile (line:editor), ~/.config/git/config (block:aliases)
```

## `line`: 一行を足す

`line` は、その行がファイルになければ足す。ファイルがなければ作る。

```console
$ cat ~/.profile
export EDITOR=nvim
```

既定では末尾に足す。先頭に入れたいときは、`position = "prepend"` を付ける。一度入った行はファイルのどこに動かされていても、そのままにされる。

## `block`: 目印で囲んだ範囲を管理する

`block` は、目印のコメントで囲んだ範囲を書く。

```console
$ cat ~/.config/git/config
[user]
	name = alice
	email = alice@example.com
[init]
	defaultBranch = main
[safe]
	directory = *
# >>> mise:aliases >>> managed by mise — do not edit between markers
[include]
	path = aliases
# <<< mise:aliases <<<
```

元の内容はそのままで、末尾にブロックが足された。次に適用するときは、目印のあいだだけが置き換えられる。宣言の `block` を書き換えれば、ファイルのその部分だけが変わる。

このブロックは前の節で配置した `~/.config/git/aliases` を読み込んでいる。エイリアスが使えるようになった。

```console
$ git st --short
?? git/
?? mise.toml
?? nvim/
?? ssh/
```

目印のコメントの記号はファイルの拡張子から決まる。Lua なら `--`、INI なら `;`、JavaScript や Go のような言語なら `//`、それ以外と、拡張子のないファイルは `#` である。合わないときは、`comment = '"'` のように指定する。たとえば `~/.vimrc` は拡張子がないので `#` になるが、Vim は `#` をコメントとして読まないので、指定が要る。

JSON のように、行のコメントを書けないファイルには、`block` は使えない。JSON、TOML、YAML、INI の特定のキーだけを管理する、`merge = true` という別の書き方がある。

## 状態を確かめる

編集も `mise dot status` に並ぶ。

```console
$ mise dot status --verbose | head -7
~/.bashrc              track                                     ~/.config/mise/config.toml  tracked
~/.config/git/aliases  copy      ~/src/dotfiles/git/aliases      ~/src/dotfiles/mise.toml    applied
~/.config/nvim         symlink   ~/src/dotfiles/nvim             ~/src/dotfiles/mise.toml    applied
~/.ssh/config          template  ~/src/dotfiles/ssh/config.tmpl  ~/src/dotfiles/mise.toml    applied
~/.profile            line:editor    ~/src/dotfiles/mise.toml  applied
~/.config/git/config  block:aliases  ~/src/dotfiles/mise.toml  applied

```

## 元に戻す

`mise dot unapply` は、配置したファイルと編集を取り除く。ただし、`line` はそのままでは取り除けない。

```console
$ mise dot unapply --dry-run
mise ERROR edits: cannot unapply these entries:
  "~/.profile" (line:editor): line edits have no ownership marker; use --force to remove the line
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
```

`block` には目印があるので、mise が書いたものだと分かる。`line` には目印がないので、その行を mise が足したのか、元からあったのかを区別できない。消してよければ、`--force` を付ける。

```console
$ mise dot unapply --dry-run --force
mise files: ~/.bashrc is tracked in place; nothing to remove (use `mise dot untrack` to stop tracking it)
remove edit ~/.profile (line:editor)
remove edit ~/.config/git/config (block:aliases)
rm ~/.config/git/aliases
rm ~/.config/nvim
rm ~/.ssh/config
rmdir ~/.ssh (if empty)
```

ここでは `--dry-run` で確かめるだけにして、配置は残しておく。

## リポジトリにコミットする

ここまでの内容をコミットし、共有のリポジトリに push する。例では GitHub のリポジトリの代わりに、同じマシンの `/srv/git/dotfiles.git` に置いた bare リポジトリを使っている。実際には、`git@github.com:alice/dotfiles.git` のような URL になる。

```console
$ git add -A && git commit -qm "Add dotfiles" && git remote add origin /srv/git/dotfiles.git && git push -q -u origin main && git log --oneline
fcaab24 Add dotfiles
```

mise が見るのは、作業ツリーのファイルだけである。`mise dot apply` は、このリポジトリのコミットや push には関わらない。
