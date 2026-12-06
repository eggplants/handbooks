# `--debug`: 外れた理由を調べる

あるはずのファイルが、検索の結果に出てこない。`--debug` を付けると、`rg` は、どのファイルをなぜ検索から外したかを、標準エラー出力に書く。

```console
$ rg --debug SECRET 2>&1 | rg -o 'ignoring \./\.env.*original: "[^"]*"'
ignoring ./.env: Ignore(IgnoreMatch(Gitignore(Glob { from: Some("./.gitignore"), original: ".env"
```

`.env` が外れた理由は `./.gitignore` の `.env` という規則である。メッセージにはどのファイルのどの規則に一致したかが書かれている。

理由の種類はメッセージの形で見分けられる。

| 出力の形 | 外れた理由 |
|---|---|
| `Ignore(IgnoreMatch(Gitignore(...)))` | 無視ファイルの規則（`from:` が規則の置き場所） |
| `Ignore(IgnoreMatch(Hidden))` | 隠しファイル、隠しディレクトリ |
| `Ignore(IgnoreMatch(Types(...)))` | `-t` や `-T` の条件に合わない |
| `found binary data at offset N` | バイナリ（先頭から `N` バイト目に NUL） |

```console
$ rg --debug SECRET 2>&1 | rg -o 'ignoring \./\.git: .*'
ignoring ./.git: Ignore(IgnoreMatch(Hidden))
$ rg --debug SECRET 2>&1 | rg -o 'ignoring (assets|docs)/[^:]*: .*'
ignoring assets/blob.dat: found binary data at offset 37
ignoring assets/logo.png: found binary data at offset 8
ignoring docs/spec.pdf: found binary data at offset 915
```

`--debug` の出力は多い。上のように、`2>&1` で標準出力にまとめて、`rg` 自身で絞ると読みやすい。

## 設定が読まれているか

`--debug` は、ファイルの絞り込みのほかに、設定ファイルが読まれたか、パスが省かれたときに標準入力とカレントディレクトリのどちらを選んだか、使うスレッドの数も出力する。

```console
$ rg --debug TODO 2>&1 | rg -o 'heuristic chose.*'
heuristic chose to search ./
$ rg --debug TODO 2>&1 | rg -o 'RIPGREP_CONFIG_PATH.*'
RIPGREP_CONFIG_PATH environment variable is not set, therefore not reading any config file
```

## `--trace`: さらに詳しい出力

`--trace` は、`--debug` の内容に加えて、検索の内部の動きも出力する。どの検索の方式を使ったかのような、性能に関わる情報が含まれる（[「PCRE2 を使うと速さはどう変わるか」](../performance/pcre2-speed.md)）。ふだんの調査には `--debug` で足りる。
