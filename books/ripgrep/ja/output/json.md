# `--json`: 結果を JSON Lines で出力する

`rg` の出力を、別のプログラムで処理したい。パスと行を `:` で区切った形は、パスや行に `:` が含まれていると、区切りが曖昧になる。`--json` は、結果を、1 行に 1 つの JSON のオブジェクトとして出力する（JSON Lines）。

```console
$ rg --json TODO README.md
{"type":"begin","data":{"path":{"text":"README.md"}}}
{"type":"match","data":{"path":{"text":"README.md"},"lines":{"text":"TODO: document the server mode.\n"},"line_number":15,"absolute_offset":181,"submatches":[{"match":{"text":"TODO"},"start":0,"end":4}]}}
{"type":"end","data":{"path":{"text":"README.md"},"binary_offset":null,"stats":{"elapsed":{"secs":0,"nanos":33448,"human":"0.000033s"},"searches":1,"searches_with_match":1,"bytes_searched":213,"bytes_printed":259,"matched_lines":1,"matches":1}}}
{"data":{"elapsed_total":{"human":"0.000438s","nanos":437654,"secs":0},"stats":{"bytes_printed":259,"bytes_searched":213,"elapsed":{"human":"0.000033s","nanos":33448,"secs":0},"matched_lines":1,"matches":1,"searches":1,"searches_with_match":1}},"type":"summary"}
```

出力は次の 5 種類のメッセージの並びである。

| `type` | 内容 |
|---|---|
| `begin` | ファイルの検索を始めた（一致があるファイルだけ） |
| `match` | 一致した行。パス、行番号、行の中身、一致した部分の位置を含む |
| `context` | 前後の行（`-A`、`-B`、`-C` を指定したとき） |
| `end` | ファイルの検索を終えた。そのファイルの統計を含む |
| `summary` | 検索全体の統計。最後に 1 回だけ出る |

`match` の `submatches` は一致した部分の文字列と、行の中でのバイトの位置（`start` と `end`）である。

## `jq` で取り出す

行ごとに JSON なので、`jq` で必要な部分を取り出せる。

```console
$ rg --json TODO README.md | jq -c 'select(.type == "match") | .data.lines.text'
"TODO: document the server mode.\n"
```

## `text` と `bytes`

パスや行の中身は、UTF-8 として正しければ `{"text": "..."}` で、正しくなければ、`{"bytes": "..."}`（Base64 でエンコードしたバイト列）で出力される。Shift_JIS のファイルの行は、後者になる。

```console
$ rg --json 30 legacy/sjis.txt | head -2
{"type":"begin","data":{"path":{"text":"legacy/sjis.txt"}}}
{"type":"match","data":{"path":{"text":"legacy/sjis.txt"},"lines":{"bytes":"g16DQ4OAg0GDRYNngs0zMJViCg=="},"line_number":2,"absolute_offset":23,"submatches":[{"match":{"text":"30"},"start":14,"end":16}]}}
```

## ほかの出力形式との関係

`--json` は、`-c`、`--count-matches`、`-l`、`--files-without-match`、`--files` のような、出力の形を変えるオプションと一緒には使えないと、公式のマニュアルは書いている。16.0.0 で試すと、エラーにはならず、コマンドラインのあとに書いたほうが有効になった。

```console
$ rg --json -l TODO README.md
README.md
```

`--json` は、`-o`、`-r`、`--heading`、`-M` のような、標準の出力を整えるオプションの影響を受けない。行番号は `-n` を付けなくても出力される。`--stats` も自動で有効になるので、`end` と `summary` に統計が入る。
