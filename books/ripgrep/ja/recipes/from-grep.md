# `grep` / `git grep` から移る

`grep` の癖で `rg` を使うと、ほとんどの場面でそのまま動く。ただし、同じ名前で意味の違うオプションがあり、そこでつまずきやすい。

## `grep` との対応

| `grep` | `rg` |
|---|---|
| `grep -rn PAT .` | `rg PAT`（端末では行番号が付く）、パイプの先では `rg -n PAT` |
| `grep -F STR` | `rg -F STR` |
| `grep -P PAT` | `rg -P PAT` |
| `grep --include='*.py'` | `rg -g '*.py'` または `rg -t py` |
| `grep --exclude-dir=DIR` | `rg -g '!DIR/'`（`.gitignore` に載っていれば、指定は要らない） |
| `grep -l PAT` | `rg -l PAT` |
| `grep -L PAT` | `rg --files-without-match PAT` |
| `grep -h PAT` | `rg -I PAT` |
| `grep -s PAT` | `rg --no-messages PAT` |
| `grep -z PAT` | `rg --null-data PAT` |
| `grep -Z -l PAT` | `rg -0 -l PAT` |

`grep -E` の拡張正規表現は `rg` の初期設定の正規表現と、書き方がほぼ同じである。`grep -E 'A|B'` は、`rg 'A|B'` と書く。

## 同じ名前で意味が違うオプション

**`grep` で別の意味に使うオプションは、そのまま `rg` に打つと、別の動作になる。** エラーにならないものもあるので、結果が期待と違うときは、まずオプションの意味を疑う。

| オプション | `grep` | `rg` |
|---|---|---|
| `-r` | 再帰的に検索する | 一致した部分を置き換えて出力する（`--replace`） |
| `-h` | ファイル名を出さない | ヘルプを表示する |
| `-L` | 一致のないファイルを出す | シンボリックリンクをたどる（`--follow`） |
| `-s` | エラーのメッセージを出さない | 大文字と小文字を区別する（`--case-sensitive`） |
| `-z` | NUL 区切りのデータを検索する | 圧縮ファイルを検索する（`--search-zip`） |
| `-I` | バイナリを検索しない | ファイル名を出さない（`--no-filename`） |
| `-U` | バイナリとして扱う | 複数行にまたがって検索する（`--multiline`） |

## 正規表現の違い

`rg` は、基本正規表現（BRE）ではなく、拡張正規表現に近い構文を読む。BRE の癖で書くと、意味が変わる。

```console
$ rg -c 'TODO\|FIXME' src; echo "exit=$?"
exit=1
$ rg -c 'TODO|FIXME' src
src/acme/config.py:1
src/acme/server.py:1
src/acme/utils.py:1
src/acme/tasks.py:1
```

1 つ目は、BRE の選択（`\|`）のつもりで書いたが、`rg` は、`\|` を文字としての `|` と読むので、何にも一致しない。`(` と `)` もグループを表す記号である。文字としての括弧は `\(` と書く。単語の境界は `\<` と `\>` と、`\b` のどれでも書ける。

## ロケールに従わない

`grep` は、ロケールの設定（`LC_ALL`）で、文字の扱いが変わる。`rg` は、ロケールに従わず、常に UTF-8 と Unicode で扱う。`LC_ALL=C` で `grep` を速くする工夫は `rg` には要らない。

## `git grep` との違い

`git grep` は、Git が管理している（追跡している）ファイルだけを検索する。`rg` は、作業ツリーのファイルを検索するので、まだ `git add` していないファイルも、`.gitignore` に載っていなければ検索する。

```console
$ echo 'TODO: new' > new.py
$ git grep -l TODO
README.md
bin/acme-deploy
src/acme/config.py
src/acme/server.py
web/app.js
$ rg -l TODO | sort
README.md
bin/acme-deploy
new.py
src/acme/config.py
src/acme/server.py
web/app.js
$ git grep -l --untracked TODO
README.md
bin/acme-deploy
new.py
src/acme/config.py
src/acme/server.py
web/app.js
```

`git grep` は、`new.py` を見つけなかった。`rg` は見つけた。`git grep --untracked` を付ければ、`git grep` でも、追跡していないファイルを検索できる。

逆に、`.gitignore` に載っていても、追跡されているファイルは、`git grep` が検索し、`rg` は検索しない。`git add -f` で、無視されているログファイルを追跡させて確かめる。

```console
$ echo 'TODO x' >> logs/app.log
$ git add -f logs/app.log
$ git grep -l TODO logs
logs/app.log
$ rg -l TODO logs; echo "exit=$?"
exit=1
```

Git の履歴にあるファイルや、特定のコミットの内容の検索は、`git grep` の仕事である。`rg` は、作業ツリーのファイルだけを対象にする。

## `rg` が向かないとき

どの環境にも入っていて、同じ動作をすることを前提にするシェルスクリプトには、`grep` のほうが向く。POSIX の規格には、`rg` は従っていない。
