# `.gitignore` / `.ignore` / `.rgignore`: 無視ファイルの優先順位

`rg` は、`.gitignore` の書き方で書かれた複数のファイルから、無視する規則を集める。書き方はどのファイルでも同じで、規則の詳細は `man gitignore` にある。

| 無視ファイル | 内容 | 外すオプション |
|---|---|---|
| グローバルな gitignore | Git の `core.excludesFile` で指定したファイル。指定がなければ `$XDG_CONFIG_HOME/git/ignore` | `--no-ignore-global` |
| `.git/info/exclude` | そのリポジトリだけに効く除外の規則 | `--no-ignore-exclude` |
| `.gitignore` | Git で管理しないファイルの規則 | `--no-ignore-vcs` |
| `.ignore` | ripgrep 以外のツールにも通じる、検索用の除外の規則 | `--no-ignore-dot` |
| `.rgignore` | ripgrep だけに効く除外の規則 | `--no-ignore-dot` |
| `--ignore-file` で渡したファイル | コマンドラインで追加する規則 | `--no-ignore-files` |

すべての規則をまとめて外すのは `--no-ignore` である。ただし、`--ignore-file` で渡したファイルは明示した指定として扱われるので、`--no-ignore` では外れない。外すには `--no-ignore-files` を足す。

![無視ファイルの規則が重なる順序。.rgignore が .ignore より、.ignore が .gitignore より優先される](../images/ignore-layers.svg)

## 優先順位

複数のファイルの規則が食い違うときは、優先順位の高いファイルの規則が使われる。`.ignore` は `.gitignore` に優先し、`.rgignore` は `.ignore` に優先する。`--ignore-file` で渡したファイルは、ディレクトリの中で見つかる無視ファイルより優先順位が低い。

この仕組みを使うと、Git では管理しないが検索はしたいディレクトリを、`.ignore` で検索の対象に戻せる。`acme` の `.gitignore` は `build/` を無視している。

```console
$ rg --files | rg build; echo "exit=$?"
exit=1
$ printf '!build/\n' > .ignore
$ rg --files | rg build
build/bundle.js
```

`.ignore` に `!build/` と書くと、`!` は「無視しない」を意味するので、`build/` が検索の対象に戻った。`.rgignore` に同じ規則を逆向きに書くと、さらに優先される。

```console
$ printf 'build/\n' > .rgignore
$ rg --files | rg build; echo "exit=$?"
exit=1
```

## 親ディレクトリの無視ファイル

無視ファイルは検索を始めたディレクトリだけでなく、親のディレクトリにあるものも読まれる。`.gitignore` は、同じ Git のリポジトリの中にある親のものだけが対象になる。`.ignore` と `.rgignore` はリポジトリの外の親ディレクトリのものも読まれる。

```console
$ echo '*.md' > ~/.ignore
$ rg --files | rg -c '\.md'; echo "exit=$?"
exit=1
$ rg --no-ignore-parent --files | rg -c '\.md'
3
```

ホームディレクトリの `.ignore` に書いた `*.md` がその下の `acme` の検索にも効いて、3 つの Markdown ファイルが外れた。`--no-ignore-parent` を付けると、親ディレクトリの無視ファイルを読まなくなる。

## グローバルな gitignore と `.git/info/exclude`

Git の設定でホームディレクトリに置いた除外の規則（グローバルな gitignore）も、`rg` は読む。`core.excludesFile` が設定されていなければ、`$XDG_CONFIG_HOME/git/ignore` を探し、`XDG_CONFIG_HOME` も未設定なら `~/.config/git/ignore` を探す。`.git/info/exclude` は、リポジトリの中だけに効かせて、コミットはしたくない規則を書くところである。

```console
$ mkdir -p ~/.config/git
$ echo 'data/' > ~/.config/git/ignore
$ rg --files | rg -c data; echo "exit=$?"
exit=1
$ rg --no-ignore-global --files | rg -c data
6
```

## `--ignore-file`: コマンドで規則を足す

使い捨ての除外の規則はファイルに書いて `--ignore-file` で渡せる。規則はコマンドを実行したディレクトリからの相対パスとして解釈される。

```console
$ printf 'web/\n' > my.ignore
$ rg --ignore-file my.ignore --files | rg -c web; echo "exit=$?"
exit=1
```

## 大文字と小文字を区別しない

無視ファイルの規則は初期設定では大文字と小文字を区別する。Windows や macOS のような、区別しないファイルシステムで使うときは、`--ignore-file-case-insensitive` を付ける。ただし、検索が大きく遅くなることがあるので、初期設定では無効になっている。
