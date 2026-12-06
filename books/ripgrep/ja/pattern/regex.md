# 正規表現の構文

`rg` の初期設定のエンジンが読む構文は、Rust の regex ライブラリのものである。POSIX の基本正規表現（BRE）や拡張正規表現（ERE）とは違い、`\d` や `\w`、`(?i)` のような記法をそのまま使える。ERE と共通する書き方も多い。公式の構文の説明は <https://docs.rs/regex/1/regex/#syntax> にある。

## よく使う書き方

| 書き方 | 意味 |
|---|---|
| `.` | 改行以外の 1 文字 |
| `\d`、`\w`、`\s` | 数字、単語を作る文字、空白（どれも Unicode の範囲） |
| `\D`、`\W`、`\S` | 上の 3 つの否定 |
| `^`、`$` | 行頭、行末 |
| `\b` | 単語の境界 |
| `[abc]`、`[^abc]`、`[a-z]` | 文字クラス |
| `[[:alpha:]]`、`[[:digit:]]` | POSIX の文字クラス |
| `*`、`+`、`?` | 0 回以上、1 回以上、0 回か 1 回 |
| `{n}`、`{n,}`、`{n,m}` | 回数の指定 |
| `*?`、`+?` | できるだけ短く一致させる |
| `(…)`、`(?:…)` | グループ、取り出さないグループ |
| `(?P<名前>…)`、`(?<名前>…)` | 名前付きグループ |
| `(?i)`、`(?s)`、`(?x)` | フラグ（大文字小文字、`.` が改行にも一致、空白とコメントを無視） |
| `\p{Greek}`、`\pL` | Unicode の文字の種類や、文字体系 |
| `\x{3042}`、`\u3042` | コードポイントで文字を指定 |

`^` と `$` は各行の先頭と末尾に一致する。`rg` は行ごとに検索するためである。

選択は `a|b` と書く。`a` または `b` に一致する。表の中では `|` がセルの区切りと読まれるので、表には載せなかった。

## 文字クラスの集合演算

文字クラスの中では、差（`--`）、共通部分（`&&`）、対称差（`~~`）が書ける。`\w` から数字を除いた、英字とアンダースコアだけの識別子を取り出す例を示す。

```console
$ rg -o '[\w--\d]+_[\w--\d]+' src/acme/config.py
4:DEFAULT_PATH
7:load_config
7:DEFAULT_PATH
8:ACME_CONFIG
14:get_timeout
```

## 名前付きグループと置換

グループに名前を付けておくと、`-r` の置換で名前を使える。

```console
$ rg -o '(?P<k>\w+) = (?P<v>\d+)' -r '$k=$v' acme.toml
3:port=8080
7:timeout=120
11:timeout=60
15:timeout=300
```

`-r` の詳しい使い方は[「`-o` / `-r`: 一致した部分を取り出して置き換える」](../output/replace.md)にある。

## 使えない書き方

初期設定のエンジンは先読み（`(?=…)`、`(?!…)`）、後読み（`(?<=…)`、`(?<!…)`）、後方参照（`\1`）を使えない。パターンに書くと、`rg` は検索を始めずにエラーで終わる。

```console
$ rg '(?=x)'; echo "exit=$?"
rg: regex parse error:
    (?:(?=x))
       ^^^
error: look-around, including look-ahead and look-behind, is not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
$ rg '(\w)\1'; echo "exit=$?"
rg: regex parse error:
    (?:(\w)\1)
           ^^
error: backreferences are not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
```

どちらのエラーも `--pcre2` を有効にすれば扱えると案内している。PCRE2 の使い方は[「`-P`: 先読みと後方参照を使う」](pcre2.md)にある。

## 改行を表す `\n` は書けない

`rg` は 1 行ずつ検索するので、パターンに改行を表す `\n` を書くことはできない。

```console
$ rg '\n'; echo "exit=$?"
rg: the literal "\n" is not allowed in a regex

Consider enabling multiline mode with the --multiline flag (or -U for short).
When multiline mode is enabled, new line characters can be matched.
exit=2
```

複数行にまたがる検索は、`-U` を付ければ、改行を含むパターンも書けるようになる（[「`-U`: 複数行にまたがって探す」](multiline.md)）。
