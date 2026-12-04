# `ln`: リンクを作る

ファイルに別名を付けたい。`ln` は二つの種類のリンクを作る。

```console
$ ln orig.txt hard.txt
$ ln -s orig.txt soft.txt
$ ls -i orig.txt hard.txt soft.txt
2 hard.txt
2 orig.txt
3 soft.txt
$ stat -c '%F: %n' orig.txt hard.txt soft.txt
regular file: orig.txt
regular file: hard.txt
symbolic link: soft.txt
$ stat -c '%h %n' orig.txt
2 orig.txt
$ rm orig.txt; cat hard.txt
data
$ cat soft.txt
cat: soft.txt: No such file or directory
```

`ln SRC DEST` はハードリンクを作る。元と同じ i ノード番号を持ち、どちらを消しても、もう一方から中身を読める。データは、すべての名前が消えたときにはじめて消える。`ln -s` はシンボリックリンク（別名の道しるべ）を作る。リンクは指す先の**パス**を覚えているだけで、元が消えると壊れる。

![ハードリンクは同じ i ノードを指し、シンボリックリンクは名前を指す](../images/ln-kinds.svg)

ハードリンクは同じファイルシステムの中のファイルにだけ作れ、ディレクトリには作れない。シンボリックリンクはどちらにも制約がない。

## `-s`: 相対パスはリンクのある場所から読む

```console
$ ln -s ../target.txt a/b/rel
$ cat a/b/rel
x
$ ln -s a/target.txt rel2; mv rel2 a/b/; cat a/b/rel2
cat: a/b/rel2: No such file or directory
```

**シンボリックリンクの相対パスはリンクを置いた場所を基準に読まれる。** 現在のディレクトリではない。2 つ目の例は作ったときのカレントディレクトリの基準で書いたリンクを動かしたので、壊れる。

## 上書きと表示

```console
$ ln -sf a/target.txt force.txt; ln -sf a/b force.txt; readlink force.txt
a/b
$ ln -sv a/target.txt verbose.txt
'verbose.txt' -> 'a/target.txt'
$ ln -r -s a/target.txt a/b/relpath; readlink a/b/relpath
../target.txt
$ ln -sn a/target.txt cur.txt
```

`-f` は既存のリンク先を消して作り直す。`-v` は表示、`-r` は`-s` のリンク先を、リンクの位置からの相対パスで書く。`-n` はリンク先がディレクトリへのシンボリックリンクでも、ディレクトリとして扱わない。

## uutils では

作り方は同じに動く。違うのはエラーメッセージで、uutils はハードリンクの失敗に、元の名前も表示する。

```console
$ ln -sv a/target.txt verbose2.txt
'verbose2.txt' -> 'a/target.txt'
$ ln -r -s a/target.txt a/b/relpath2; readlink a/b/relpath2
../target.txt
$ ln orig2.txt hard.txt
ln: failed to create hard link 'hard.txt': File exists
$ ln orig2.txt hard.txt
ln: failed to create hard link 'hard.txt' => 'orig2.txt': File exists
```
