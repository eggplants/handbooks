# `-U`: 複数行にまたがって探す

関数の定義と、その直後の docstring をまとめて探したい。行ごとの検索では、定義の行と docstring の行が別の行なので、1 つのパターンでは探せない。`-U`（`--multiline`）を付けると、改行をまたぐパターンを書ける。

```console
$ rg -U 'def \w+\(.*\):\n\s+"""' src/acme/config.py
14:def get_timeout(config, name):
15:    """Return the timeout of a task, in seconds."""
```

パターンの `\n` が定義の行末の改行に当たる。一致した範囲を含む行は行番号つきで、すべて出力される。

## `.` は改行に一致しない

`-U` を付けても、`.` は改行に一致しない。`try:` から `except` までを `.*` でつなぐと、途中に改行があるので、一致しない。

```console
$ rg -U 'try:.*except' src/acme/tasks.py; echo "exit=$?"
exit=1
```

`.` を改行にも一致させるには、`--multiline-dotall` を付ける。パターンの中で `(?s)` を書いても同じである。

```console
$ rg -U --multiline-dotall 'try:.*except' src/acme/tasks.py
15:    try:
16:        result = subprocess.run(
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
18:        )
19:    except subprocess.TimeoutExpired:
$ rg -U '(?s)try:.*?except' src/acme/tasks.py
15:    try:
16:        result = subprocess.run(
17:            config["tasks"][name]["cmd"], shell=True, timeout=timeout
18:        )
19:    except subprocess.TimeoutExpired:
```

2 つ目のパターンの `.*?` はできるだけ短く一致させる書き方で、最初の `except` で止まる。

## 一致した部分だけを出す

`-o` を組み合わせると、一致した範囲だけを出力する。

```console
$ rg -U -o 'def \w+\(.*\):\n\s+"""[^"]+' src/acme/config.py
14:def get_timeout(config, name):
15:    """Return the timeout of a task, in seconds.
```

## 大きなファイルに使うときの注意

複数行の検索は、ファイルを少しずつ読みながら進めることができない。一致が何行にまたがるか分からないので、`rg` はファイルの全体をメモリに載せる必要がある。巨大なファイルに `-U` を使うと、メモリを多く使う。パターンが複数行にまたがらないと `rg` が判断できる場合は、`-U` を付けても、行ごとの速い検索を使う。
