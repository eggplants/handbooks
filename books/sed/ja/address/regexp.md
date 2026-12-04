# `/regexp/`: パターンに合う行

`/正規表現/` はパターン空間（行）の中に、その正規表現に合う部分がある行を選ぶ。行全体が合う必要はない。

```console
$ sed -n '/an/p' fruits.txt
banana
```

`banana` の中に `an` があるので、選ばれた。正規表現の書き方は[「正規表現」](../regex/README.md)の章で説明する。

## `/` 以外の区切り

パスを含む正規表現は、`/` を打ち消す `\/` が増えて読みにくい。アドレスの正規表現は `\` に続けた文字を区切りにして、`\%正規表現%` の形で書ける。

```console
$ echo '/usr/bin/sed' | sed -n '\%^/usr%p'
/usr/bin/sed
```

区切りの文字が正規表現の中に現れるときは、バックスラッシュを付けて、その文字自体を表す。

```console
$ echo 'a,b' | sed -n '\,a\,b,p'
a,b
```

## `I`: 大文字と小文字を区別しない

アドレスの閉じの `/` のあとに `I` を付けると、大文字と小文字を区別しなくなる。

```console
$ printf 'Error\nerror\nOK\n' | sed -n '/error/Ip'
Error
error
```

## 空の正規表現は、直前の正規表現を使う

`//` のように中身が空の正規表現は、最後に使った正規表現を指す。`s` コマンドと組み合わせると、アドレスと同じ文字列を二度書かずに済む。

```console
$ echo 'foo bar' | sed '/foo/s//X/'
X bar
```

一度も正規表現を使っていない段階で `//` を使うとエラーになる。`I` を付けたアドレスのあとの `s//` は直前のアドレスの正規表現を、その `I` ごと使う。

```console
$ echo 'Foo' | sed '/foo/Is//X/'
X
$ echo 'foo' | sed 's//X/'
sed: -e expression #1, char 0: no previous regular expression
```
