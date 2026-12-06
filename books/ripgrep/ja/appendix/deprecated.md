# 非推奨のオプション

次のオプションは非推奨で、新しい指定に置き換えられている。16.0.0 でも使えるが、将来のバージョンで削除されるかもしれない。

| 非推奨のオプション | 置き換え | 内容 |
|---|---|---|
| `--auto-hybrid-regex` | `--engine auto` | 初期設定のエンジンで読めないパターンのときだけ、PCRE2 を使う |
| `--no-pcre2-unicode` | `--no-unicode` | PCRE2 の Unicode の解釈を止める |
| `--sort-files` | `--sort path` | 結果をパスの昇順に並べる |

`--sort-files` は、`--sort path` と同じく、検索を 1 つのスレッドで行う（[「`--sort` / `--sortr`: 並び順を決める」](../output/sort.md)）。

```console
$ rg --auto-hybrid-regex -o '(?<=port = )\d+' acme.toml
3:8080
$ rg --engine auto -o '(?<=port = )\d+' acme.toml
3:8080
```

2 つのコマンドは同じ結果になった。
