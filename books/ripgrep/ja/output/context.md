# `-A` / `-B` / `-C`: 前後の行を表示する

一致した行だけでは、前後の流れが分からないことがある。`-C`（`--context`）に行数を渡すと、一致した行の前後の行も出力する。

```console
$ rg -C 1 'timeout = ' acme.toml
6-cmd = "make build"
7:timeout = 120
8-
--
10-cmd = "pytest -q"
11:timeout = 60
12-
--
14-cmd = "bin/acme-deploy production"
15:timeout = 300
```

一致した行は `行番号:` で、前後の行は `行番号-` で始まる。区切りが `:` か `-` かで、見分けられる。離れた位置にある一致のあいだには、`--` の行が入る。

| オプション | 内容 |
|---|---|
| `-A N`、`--after-context` | 一致した行の後ろ N 行を出力する |
| `-B N`、`--before-context` | 一致した行の前の N 行を出力する |
| `-C N`、`--context` | 前後の N 行を出力する |

![一致した行と、その前後の行。一致した行は行番号のあとに「:」、前後の行は「-」が付く](../images/context.svg)

```console
$ rg -A 2 'def retry' src/acme/utils.py
11:def retry(func, attempts=3, delay=1.0):
12-    for attempt in range(1, attempts + 1):
13-        try:
$ rg -B 2 -n 'raise TaskError' src/acme/tasks.py
18-        )
19-    except subprocess.TimeoutExpired:
20:        raise TaskError(f"task {name} timed out after {timeout}s")
```

前後の行が重なる 2 つの一致は、1 つのまとまりとして出力される。

## 区切りを変える

一致のまとまりの区切りは `--context-separator` で変えられる。

```console
$ rg --context-separator '~~' -A 1 'timeout = ' acme.toml
7:timeout = 120
8-
~~
11:timeout = 60
12-
~~
15:timeout = 300
```

行番号と本文のあいだの記号（`:` と `-`）は、`--field-match-separator` と `--field-context-separator` で変える。

```console
$ rg --field-match-separator '|' -n TODO README.md
15|TODO: document the server mode.
```

## 色で前後の行を見分ける

端末では前後の行の見た目を変えて、一致した行を目立たせることもできる（[「`--color` / `--colors`: 色を決める」](color.md)の `highlight`）。
