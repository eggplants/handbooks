# `cp` / `mv` / `rm` / `mkdir`: ファイルを動かす

```console
$ mkdir backup
$ cp access.log backup/
$ ls backup
access.log
$ cp access.log backup/access.log.1
$ mv backup/access.log.1 backup/old.log
$ ls backup
access.log
old.log
```

`mkdir` はディレクトリを作る。`cp` はファイルを複製し、宛先がディレクトリならその中に同じ名前で置く。`mv` は名前を変えるか、別のディレクトリへ移す。

ディレクトリごと扱うには、`cp -r`、`rm -r` を使う。

```console
$ cp -r proj proj.bak
$ ls proj.bak
Makefile
README.md
docs
src
$ rm -r proj.bak
$ ls
access.log
backup
proj
```

`rm` はごみ箱を通さずにファイルを消す。取り消す手段はない。確かめながら消すなら `-i`、何を消したかを見るなら `-v` を付ける。

```console
$ rm -v backup/old.log backup/access.log
removed 'backup/old.log'
removed 'backup/access.log'
$ rmdir backup
$ rmdir backup
rmdir: failed to remove 'backup': No such file or directory
```

`rmdir` は空のディレクトリだけを消す。1 回目は、中身を消して空にしたので成功し、2 回目は、ディレクトリがもうないのでエラーになる。

## 気をつけたい挙動

**`mv` と `cp` は宛先に同名のファイルがあれば、確認なしで上書きする。** 上書きを避けるには `-n`（既存を残す）か `-i`（確認する）を付ける。

```console
$ cp -n b.txt a.txt; cat a.txt
old
$ cp b.txt a.txt; cat a.txt
new
```

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ mkdir backup
$ cp access.log backup/
$ mv backup/access.log backup/old.log
$ rm -v backup/old.log
removed 'backup/old.log'
```
