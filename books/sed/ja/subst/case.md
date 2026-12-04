# `\U` / `\L` / `\u` / `\l` / `\E`: 大文字と小文字を変換する

GNU sed の置き換えには、大文字と小文字を切り替える拡張がある。

| 書き方 | 働き |
|---|---|
| `\U` | 以降を大文字にする |
| `\L` | 以降を小文字にする |
| `\u` | 次の 1 文字だけを大文字にする |
| `\l` | 次の 1 文字だけを小文字にする |
| `\E` | `\U` や `\L` の効果を終える |

行全体を大文字にするには、一致した全体を表す `&` の前に `\U` を置く。

```console
$ echo 'hello world' | sed 's/.*/\U&/'
HELLO WORLD
$ echo 'Hello World' | sed 's/.*/\L&/'
hello world
```

単語の先頭だけを大文字にするには、`\u` を使う。

```console
$ echo 'hello world' | sed 's/\w\+/\u&/g'
Hello World
```

`\E` で効果を止めると、一部だけを変換できる。

```console
$ echo 'hello world' | sed -E 's/(\w+) (\w+)/\U\1\E \2/'
HELLO world
```

変換は日本語のような大文字小文字のない文字には影響しない。
