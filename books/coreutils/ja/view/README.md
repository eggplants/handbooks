# ファイルの中身を見る

ログの末尾だけを見たい。設定ファイルに行番号を付けたい。バイナリに何が入っているかを調べたい。ファイルの中身を見るコマンドは、全体を出すもの、一部を切り出すもの、数えるもの、バイト列を読むものに分けられる。

この章の例は前の章に続き、次の `access.log` と小さなプロジェクト `proj` を使う。

```console
$ wc -l access.log
12 access.log
$ ls -R proj
proj:
Makefile
README.md
docs
src

proj/docs:
usage.txt

proj/src:
main.c
util.c
```
