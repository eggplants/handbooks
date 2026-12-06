# 自動の絞り込み

`rg` は、ディレクトリをたどっているあいだ、人が読む対象ではないと考えられるファイルを、何も指定しなくても外す。

| 自動で外れるもの | 戻すオプション |
|---|---|
| `.gitignore` などの無視ファイルに載っているファイル | `--no-ignore` |
| 隠しファイル、隠しディレクトリ（名前が `.` で始まる） | `--hidden`（`-.`） |
| バイナリファイル | `--binary`、`-a` |
| シンボリックリンクの先 | `-L`（`--follow`） |

3 つのオプションの組み合わせを 1 つにまとめた `-u` もある（[「`-u`: 絞り込みを段階的に外す」](unrestricted.md)）。

## 外れるのは、たどる途中で見つけたファイルだけ

この絞り込みはディレクトリをたどる途中で見つけたファイルにだけ適用される。名前を直接渡したファイルは、`.gitignore` に載っていても、隠しファイルでも、検索される（[「検索先: ファイル、ディレクトリ、標準入力」](../basics/paths.md)）。

## 無視ファイルが効くのは Git のリポジトリの中

`.gitignore` の規則が使われるのは、`.git` ディレクトリのある Git のリポジトリの中を検索するときだけである。リポジトリではない場所に `.gitignore` だけがあっても、`rg` は読まない。

```console
$ cd ../notes
$ rg TODO
memo.tmp
1:TODO delete this memo

todo.txt
2:write the handbook TODO
```

`notes` には `*.tmp` を無視する `.gitignore` があるが、Git のリポジトリではないので、`memo.tmp` も検索された。リポジトリではない場所でも `.gitignore` に従わせるには、`--no-require-git` を付ける。

```console
$ rg --no-require-git TODO
todo.txt
2:write the handbook TODO
$ cd ../acme
```

`.ignore` や `.rgignore` は Git のリポジトリかどうかに関係なく読まれる。

## バイナリは、開いてから外れる

バイナリファイルはディレクトリをたどる段階では見分けられない。`rg` がファイルを開いて、中身に NUL バイトがあることが分かった時点で、検索から外れる。そのため、`--files` で一覧すると、バイナリファイルも載る。

```console
$ rg --files assets
assets/blob.dat
assets/logo.png
$ rg SECRET assets
```

1 つ目は `assets` のファイルを 2 つとも出力した。2 つ目は何も出力しない。バイナリファイルの扱いは[「`--binary` / `-a`: バイナリファイルを扱う」](../encoding/binary.md)で説明する。
