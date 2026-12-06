# `RIPGREP_CONFIG_PATH`: 設定ファイルを読み込む

設定ファイルはどこに置いてもよい。`~/.config/ripgrep/rc` や `~/.ripgreprc` のように、自分で決めた場所に置いて、そのパスを `RIPGREP_CONFIG_PATH` に入れる。シェルの起動ファイル（`~/.bashrc` や `~/.zshrc`）に書いておけば、毎回読み込まれる。

```sh
# ~/.bashrc や ~/.zshrc に書く
export RIPGREP_CONFIG_PATH="$HOME/.config/ripgrep/rc"
```

## 書き方

設定ファイルの規則は 2 つである。

1. 1 行がコマンドラインの 1 つの引数になる（前後の空白は取り除かれる）。
2. 空行と、`#` で始まる行（`#` の前に空白があってもよい）は、無視される。

```console
$ mkdir -p ~/.config/ripgrep
$ printf '# 大文字を含むときだけ、大文字と小文字を区別する\n--smart-case\n\n# 長い行は 20 バイトで省く\n--max-columns=20\n\n# .git の中は検索しない\n--glob=!.git/*\n' > ~/.config/ripgrep/rc
$ cat ~/.config/ripgrep/rc
# 大文字を含むときだけ、大文字と小文字を区別する
--smart-case

# 長い行は 20 バイトで省く
--max-columns=20

# .git の中は検索しない
--glob=!.git/*
```

引用符やバックスラッシュによるエスケープは使えない。1 行の中身がそのまま 1 つの引数として `rg` に渡される。そのため、`--glob=!.git/*` のように、シェルが特別に扱う文字も、引用符なしで書く。

## 値のあるオプションの書き方

値を取るオプションは `=` でつなぐか、オプションと値を別の行に書く。

```text
--max-columns=150
--type-add
web:*.{html,css,js}
```

2 番目の書き方は `--type-add` と `web:*.{html,css,js}` を、2 行に分けている。**オプションと値を、空白でつないで同じ行に書くことはできない。** 行全体が 1 つの引数として扱われるので、`--max-columns 150` という名前のオプションを探して、エラーになる。

```console
$ printf -- '--max-columns 150\n' > bad.rc
$ RIPGREP_CONFIG_PATH=bad.rc rg TODO README.md; echo "exit=$?"
rg: unrecognized flag --max-columns 150

similar flags that are available: --max-columns, --max-columns-preview
exit=2
```

## 読み込まれたかを確かめる

設定ファイルが読まれたかは、`--debug` で確かめられる。

```console
$ RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc rg --debug TODO README.md 2>&1 | rg -o 'arguments loaded.*'
arguments loaded from config file: ["--smart-case", "--max-columns=20", "--glob=!.git/*"]
```

`RIPGREP_CONFIG_PATH` が未設定、または空のときは、設定ファイルは読まれない。パスが指すファイルがないときは、エラーのメッセージを出して、設定なしで検索を続ける。

```console
$ RIPGREP_CONFIG_PATH=$HOME/missing rg TODO README.md; echo "exit=$?"
rg: failed to read the file specified in RIPGREP_CONFIG_PATH: /home/alice/missing: No such file or directory (os error 2)
15:TODO: document the server mode.
exit=0
```

## 設定に書くもの、書かないもの

設定ファイルには毎回付けたいオプションを書く。`--smart-case`、`--max-columns`、`--colors`（[「`--color` / `--colors`: 色を決める」](../output/color.md)）、`--type-add`（[「`--type-add` / `--type-clear`: ファイルタイプを定義する」](../filter/type-define.md)）が、向いている例である。

パターンやパスは書かない。設定ファイルの内容はコマンドラインの前に足されるので、パターンを書くと、あらゆる検索のパターンになってしまう。

**`--hidden` を設定ファイルに書くと、`.git` の中も検索される。** 隠しファイルを対象にする設定を書くときは、`--glob=!.git/*` を添える。

```console
$ printf -- '--hidden\n--glob=!.git/*\n' > hidden.rc
$ RIPGREP_CONFIG_PATH=hidden.rc rg --files | rg '^\.'
.github/workflows/ci.yml
.gitignore
```
