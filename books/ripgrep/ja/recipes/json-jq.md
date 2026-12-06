# `--json` と `jq` で集計する

どのファイルに `TODO` がいくつあるかを、集計したい。`rg -c` はファイルごとの行数を出力するが、パスと数の組を、別のプログラムで処理するには、`--json` のほうが扱いやすい。`jq` は、JSON を加工するコマンドで、`rg --json` の出力に、そのまま使える（[「`--json`: 結果を JSON Lines で出力する」](../output/json.md)）。

## ファイルごとの一致の数

```console
$ rg --json TODO | jq -r 'select(.type == "end") | [.data.path.text, (.data.stats.matches | tostring)] | join("\t")'
README.md	1
bin/acme-deploy	1
web/app.js	1
src/acme/config.py	1
src/acme/server.py	1
```

`end` のメッセージは、ファイルの検索が終わるたびに 1 つ出力され、そのファイルの統計を持つ。`.data.stats.matches` が、ファイル内の一致の数である。出力はファイルの検索が終わった順で、並びは変わりうるので、安定させたいときは、`sort` に渡す。

## 全体の集計

`summary` のメッセージは最後に 1 回だけ出力される。全体の一致の数と、一致のあったファイルの数が入っている。

```console
$ rg --json TODO | jq -r 'select(.type == "summary") | .data.stats | "\(.matches) 件の一致、\(.searches_with_match) 個のファイル"'
5 件の一致、5 個のファイル
```

## 一致した部分の文字列を取り出す

`match` のメッセージの `submatches` に、一致した部分がある。`-o` を使わなくても、一致した文字列だけを取り出せる。

```console
$ rg --json 'timeout = \d+' acme.toml | jq -r 'select(.type == "match") | .data.submatches[].match.text'
timeout = 120
timeout = 60
timeout = 300
```

## 注意

`jq` で行の中身を扱うときは、`text` と `bytes` の違いに気をつける。UTF-8 として正しくない行は、`bytes` のキーになり、Base64 でエンコードされる。`.data.lines.text` を指定すると、`bytes` の行は、`null` になる。
