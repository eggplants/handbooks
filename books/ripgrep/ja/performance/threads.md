# `-j` / `RIPGREP_THREADS`: スレッド数を決める

`rg` は、検索を複数のスレッドで並列に進める。スレッドの数は初期設定では使えるコア数と 12 のうち小さいほうになる。`-j`（`--threads`）で、数を指定できる。

```console
$ rg --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 8 thread(s)
$ rg -j 2 --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 2 thread(s)
```

実行した環境のコア数は 8 だった。`--debug` は、使うスレッドの数を出力する。

`-j 1` は、スレッドを 1 つにする。共有のサーバーで、ほかの処理に影響を与えたくないときに使う。`-j 0` は、初期設定の判断に戻す。

## `RIPGREP_THREADS`: 環境変数で決める

環境変数 `RIPGREP_THREADS` に数を入れると、`-j` を付けたのと同じになる。設定ファイルに `--threads=N` と書いた場合は、コマンドラインの `-j` と同じ扱いになる。

```console
$ RIPGREP_THREADS=2 rg --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 2 thread(s)
$ RIPGREP_THREADS=2 rg -j 4 --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 4 thread(s)
```

コマンドラインの `-j` は環境変数より優先される。環境変数が `0` なら、初期設定の判断になる。数として読めない値を入れると、エラーになる。

```console
$ RIPGREP_THREADS=abc rg TODO; echo "exit=$?"
rg: invalid RIPGREP_THREADS value: "abc": invalid digit found in string
exit=2
```

## スレッドが 1 つになる場合

次の場合は、`-j` や `RIPGREP_THREADS` を指定しても、スレッドは 1 つになる。

- ファイルを 1 つだけ検索するとき（並列にできる対象がないため）
- `--sort` や `--sortr` で並び順を指定したとき

```console
$ rg --debug TODO README.md 2>&1 | rg -o 'using [0-9]+ thread.*'
using 1 thread(s)
$ rg --sort path --debug TODO 2>&1 | rg -o 'using [0-9]+ thread.*'
using 1 thread(s)
```
