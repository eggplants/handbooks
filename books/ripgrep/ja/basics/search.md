# `rg PATTERN`: カレントディレクトリを検索する

ソースの中の `TODO` を一覧したい。パターンだけを渡せば、`rg` はカレントディレクトリ以下の、検索の対象になるファイルをすべて探す。

```console
$ rg TODO
README.md
15:TODO: document the server mode.

bin/acme-deploy
7:# TODO: roll back on failure

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

web/app.js
11:// TODO: show the elapsed time of each task
```

出力はファイルごとにまとまっている。ファイルのパスが 1 行で現れ、その下に一致した行が `行番号:行の中身` の形で並ぶ。一致した部分は、端末では色が付く。

パターンは正規表現である。関数の定義を探すなら、`def` と、続く単語を表す `\w+` で書ける。

```console
$ rg 'def \w+' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):
14:def get_timeout(config, name):

src/acme/server.py
11:    def do_GET(self):
23:def serve(config=None):

src/acme/tasks.py
11:def run_task(name, config=None):
25:def list_tasks(config=None):

src/acme/utils.py
4:def format_duration(seconds):
11:def retry(func, attempts=3, delay=1.0):
```

## パターンはシェルの引用符で囲む

パターンに空白、`(`、`*`、`|` のような文字が入ると、シェルが先に解釈してしまう。パターンはいつもシングルクォートで囲むと決めておくとよい。

引用符で囲んでも、`(` は正規表現の記号として扱われる。関数の呼び出しを `load_config(` で探そうとすると、閉じていないグループとして、パターンのエラーになる。

```console
$ rg 'load_config('
rg: regex parse error:
    (?:load_config()
    ^
error: unclosed group
```

`(` を文字そのものとして探すには、`\(` と書く。正規表現の記号をすべて文字として扱うなら、`-F` を付ける（[「`-F`: 文字列として探す」](../pattern/fixed-strings.md)）。

```console
$ rg 'load_config\(' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):

src/acme/tasks.py
12:    config = config or load_config()
26:    config = config or load_config()

src/acme/server.py
24:    config = config or load_config()
$ rg -F 'load_config(' src
src/acme/config.py
7:def load_config(path=DEFAULT_PATH):

src/acme/server.py
24:    config = config or load_config()

src/acme/tasks.py
12:    config = config or load_config()
26:    config = config or load_config()
```

## `-` で始まるパターン

パターンが `-` で始まると、`rg` はそれをオプションだと解釈する。パターンであることを伝えるには、`-e` を前に付けるか、`--` を挟む。

```console
$ rg -e -foo
$ rg -- -foo
```

どちらも、`-foo` を含む行がないので、何も表示されずに終わる。`-e` は、複数のパターンを渡すときにも使う（[「`-e` / `-f`: 複数のパターンを渡す」](../pattern/multiple.md)）。

## 大文字と小文字は区別される

初期設定では大文字と小文字を区別する。`TODO` を探したあとで `todo` と打っても、一致しない。`-i` を付けると区別しなくなる（[「`-i` / `-S` / `-s`: 大文字小文字の扱いを決める」](../pattern/case.md)）。

```console
$ rg todo
$ rg -i todo src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM
```

最初のコマンドは何も出力せずに終わった。一致する行がなかったときの終了コードは、[「終了コード」](exit-status.md)で説明する。
