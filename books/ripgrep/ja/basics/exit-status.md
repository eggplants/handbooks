# 終了コード

`rg` が終了したときの終了コードは、検索の結果を表す。シェルスクリプトで検索の結果によって処理を分けるときは、この値を使う。

| 終了コード | 意味 |
|---|---|
| 0 | 一致する行が 1 つ以上見つかった |
| 1 | 一致する行がなかった |
| 2 | エラーが起きた |

```console
$ rg TODO README.md > /dev/null; echo "exit=$?"
exit=0
$ rg nothing-matches README.md; echo "exit=$?"
exit=1
$ rg 'load_config(' README.md; echo "exit=$?"
rg: regex parse error:
    (?:load_config()
    ^
error: unclosed group
exit=2
```

3 番目のコマンドは、パターンが正規表現として不正なので、検索を始める前に終了コード 2 で終わった。

## 一致があってもエラーがあれば 2

**検索の途中でエラーが起きると、一致する行が見つかっていても、終了コードは 2 になる。** 読み取りの権限がないディレクトリや、存在しないパスを渡したときが、その例である。

```console
$ rg TODO src locked; echo "exit=$?"
rg: locked: Permission denied (os error 13)
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
exit=2
```

エラーのメッセージは標準エラー出力に出て、見つかった結果は標準出力に出る。シェルスクリプトで `if rg ...` のように終了コードだけを見ると、結果が見つかっているのに失敗として扱われる。権限のないディレクトリがあり得る場所を検索するときは、注意が要る。`--no-messages` はメッセージを消すだけで、終了コードは 2 のままである。

```console
$ rg --no-messages TODO src locked; echo "exit=$?"
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
exit=2
```

## `-q`: 結果を出力せず、有無だけを返す

`-q`（`--quiet`）を付けると、`rg` は何も出力しない。一致する行を 1 つ見つけた時点で検索をやめて、終了コード 0 で終わる。条件分岐のために有無だけを知りたいときに向く。

```console
$ if rg -q FIXME src; then echo "FIXME が残っている"; fi
FIXME が残っている
```

`-q` を付けたときは、一致が見つかれば、検索の途中でエラーが起きていても終了コードは 0 になる。

```console
$ rg -q TODO locked src; echo "exit=$?"
rg: locked: Permission denied (os error 13)
exit=0
```

エラーのメッセージは出ているのに、終了コードは 0 である。メッセージの出力と終了コードは別に決まる。
