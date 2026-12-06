# `-e` / `-f`: 複数のパターンを渡す

`TODO` と `FIXME` を一度に探したい。`-e` でパターンを 2 つ渡すと、どちらかに一致する行が見つかる。

```console
$ rg -e TODO -e FIXME src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere
```

`rg 'TODO|FIXME'` と書いても同じ結果になる。`rg` は `-e` で渡されたパターンを `|` でつないだ 1 つの正規表現として扱うからである。パターンが増えるときは、1 つずつ分かれている `-e` のほうが、あとから足し引きしやすい。

`-e` を使うと、最初の引数はパターンではなく、検索するパスとして読まれる。`rg -e TODO src bin` の `src` と `bin` はどちらもパスである。

## `-f`: パターンをファイルから読む

パターンが多いときは、1 行に 1 つのパターンを書いたファイルを、`-f` で渡す。

```console
$ printf 'TODO\nFIXME\n' > patterns.txt
$ rg -f patterns.txt src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions
```

ファイルの代わりに `-` を渡すと、標準入力からパターンを読む。

```console
$ printf 'TODO\nFIXME\n' | rg -f - src
src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

src/acme/tasks.py
21:    # FIXME: log the elapsed time somewhere

src/acme/utils.py
15:        except Exception as exc:  # FIXME: catch narrower exceptions
```

`-e` と `-f` はいくつ組み合わせてもよい。

**パターンのファイルに空行があると、すべての行に一致する。** 空のパターンはどんな行にも一致するからである。ファイルの途中や末尾に空行を入れてしまうと、検索の対象のすべての行が出力される。

```console
$ printf 'TODO\n\nFIXME\n' > patterns2.txt
$ rg -c -f patterns2.txt src/acme/__init__.py
3
$ wc -l < src/acme/__init__.py
3
```

`src/acme/__init__.py` には `TODO` も `FIXME` もないが、3 行ある行のすべてが一致した。パターンのファイルを作るときは、`grep -v '^$'` などで空行を除いておくと安全である。

中身が空のファイル（`-f /dev/null` など）を渡すと、パターンが 0 個になり、何にも一致しない。
