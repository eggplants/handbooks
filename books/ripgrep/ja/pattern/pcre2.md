# `-P`: 先読みと後方参照を使う

設定ファイルの `timeout =` の直後にある数字だけを取り出したい。`timeout =` まで含めずに数字だけを取り出すには、「直前に `timeout =` がある位置」という条件を表す後読みが要る。初期設定のエンジンは後読みを持たないので、`-P`（`--pcre2`）で PCRE2 に切り替える。

```console
$ rg -P -o '(?<=timeout = )\d+' acme.toml
7:120
11:60
15:300
```

PCRE2 は先読み（`(?=…)`、`(?!…)`）、後読み（`(?<=…)`、`(?<!…)`）、後方参照（`\1`）を使える。

## 後方参照: 同じ語の繰り返しを探す

文章の中で、同じ語を続けて書いてしまった箇所（`the the`）を探す例である。`(\w+) \1` は、グループ 1 に一致した文字列が、空白のあとにもう一度現れるところに一致する。

```console
$ rg -P '(\w+) \1' docs/architecture.md
3:acme reads the the configuration file once at startup. Each task is a shell
9:- `acme.tasks` runs a task and measures how long it took.
```

`the the` の行のほかに、`it took` の行も一致した。`(\w+)` が、`it` の最後の `t` だけに一致できるためである。語の境界を付けると、語としての繰り返しに絞れる。

```console
$ rg -P '\b(\w+) \1\b' docs/architecture.md
3:acme reads the the configuration file once at startup. Each task is a shell
```

## 先読み: 条件を付けて探す

行頭がコメントの記号ではない行の `TODO` だけを探すといった、否定の条件も先読みで書ける。

```console
$ rg -P '^(?!#).*TODO' README.md
15:TODO: document the server mode.
```

## `--engine`: エンジンを選ぶ

`-P` は、エンジンを選ぶオプションの略記である。`--engine` で、3 つの値を選べる。

| 指定 | 内容 |
|---|---|
| `--engine default` | 初期設定のエンジンを使う |
| `--engine pcre2` | PCRE2 を使う（`-P` と同じ） |
| `--engine auto` | 初期設定のエンジンでパターンをコンパイルできればそれを使い、できなければ PCRE2 を使う |

`auto` は、先読みのように、初期設定のエンジンでは読めないパターンのときに、PCRE2 を選ぶ。PCRE2 が組み込まれていなければ、選べるエンジンは 1 つしかないので、指定しても何も変わらない。選ぶ基準は今後のバージョンで変わることがあると、公式のマニュアルは断っている。

```console
$ rg --engine auto -o '(?<=port = )\d+' acme.toml
3:8080
$ rg --engine default -o '(?<=port = )\d+' acme.toml; echo "exit=$?"
rg: regex parse error:
    (?:(?<=port = )\d+)
       ^^^^
error: look-around, including look-ahead and look-behind, is not supported

Consider enabling PCRE2 with the --pcre2 flag, which can handle backreferences
and look-around.
exit=2
```

同じ働きをする古いオプション `--auto-hybrid-regex` は非推奨で、`--engine auto` に置き換えられている。

## PCRE2 が組み込まれていないとき

PCRE2 はビルドの機能として組み込まれているときだけ使える。`rg --version` の `features:` が `-pcre2` なら、`-P` はエラーになる。次の例だけは PCRE2 を組み込まずに自分でビルドした `rg` で実行した。

```console
$ rg -P '(\w{10})\1'
rg: PCRE2 is not available in this build of ripgrep
```

使っている `rg` の PCRE2 のバージョンは、`--pcre2-version` で確かめられる。

```console
$ rg --pcre2-version
PCRE2 10.45 is available (JIT is available)
```

`-P` を付けると、検索の速さが変わることがある。パターンによって、遅くなる場合も、速くなる場合もある（[「PCRE2 を使うと速さはどう変わるか」](../performance/pcre2-speed.md)）。
