# `y`: 文字を一対一で置き換える

`y/元の文字/変換後の文字/` は `tr` のように、文字を 1 文字ずつ対応させて置き換える。

```console
$ echo 'hello' | sed 'y/el/ip/'
hippo
```

元の文字と変換後の文字の数は、同じでなければならない。数が違うとエラーになる。

```console
$ echo 'あいう' | sed 'y/あい/アイ/'
アイう
$ echo 'あいう' | sed 'y/あい/ABC/'
sed: -e expression #1, char 13: 'y' command strings have different lengths
```

UTF-8 のロケールなら、日本語の文字も 1 文字として扱われる。

`s` と違って、`y` は正規表現を使えない。範囲の指定（`a-z`）もできず、すべての文字を並べる必要がある。`\n`、`\t`、`\\` は使える。

```console
$ echo 'a b c' | sed 'y/ /\n/'
a
b
c
```

大文字と小文字の変換は、`y/abc.../ABC.../` と書くより、`s/.*/\U&/` のほうが短い。
