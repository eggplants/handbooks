# YouTube からダウンロードする

yt-dlp の利用の多くは YouTube が相手である。そして、うまくいかないという相談の多くも YouTube についてのものである。YouTube は、公式のアプリやブラウザー以外からの取得を難しくする仕組みを、年を追って足してきた。yt-dlp はそのたびに対応しているが、yt-dlp だけでは完結しなくなっていて、外部のプログラムの助けが要る。

ほかのサイトだけを使うなら、この章は読み飛ばしてよい。

## JavaScript の計算と EJS

YouTube は動画のデータの URL をそのままでは渡さない。プレーヤーの JavaScript に含まれる計算を解いて、URL を完成させることを求める。この計算はたびたび書き換えられる。

yt-dlp はこの計算を自分では解かない。YouTube のプレーヤーの JavaScript を、外部の JavaScript ランタイムで実行して答えを得る。この仕組みを EJS（External JavaScript）と呼ぶ。部品は三つある。

![yt-dlp は、YouTube のプレーヤーの計算を、yt-dlp-ejs のスクリプトを使って JavaScript ランタイムに解かせる](../images/ejs.svg)

- yt-dlp の本体。YouTube からプレーヤーの JavaScript を取得する。
- `yt-dlp-ejs`。計算を解くためのスクリプトを収めたパッケージである。
- JavaScript ランタイム。スクリプトを実行する。既定では Deno が使われる。

三つがそろっていると、抽出のログに次の一行が出る。

```text
[youtube] [jsc:deno] Solving JS challenges using deno
```

## ランタイムがないとき

ランタイムが見つからないと、yt-dlp は警告を出して、計算の要らない範囲で続ける。

```console
$ yt-dlp --no-js-runtimes -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
WARNING: [youtube] No supported JavaScript runtime could be found. Only deno is enabled by default; to use another runtime add  --js-runtimes RUNTIME[:PATH]  to your command/config. YouTube extraction without a JS runtime has been deprecated, and some formats may be missing. See  https://github.com/yt-dlp/yt-dlp/wiki/EJS  for details on installing one
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] Available formats for SkVqJ1SGeL0:
...
```

`--no-js-runtimes` は、ランタイムを使わせないオプションで、ここではランタイムがない状態を再現するために付けている。

警告のとおり、ランタイムなしでの取得は非推奨になっていて、形式の一部が欠ける。本書の例の動画では、映像と音声が一つになった `18` が一覧から消えた。動画によっては、もっと多くの形式が欠けたり、まったく取れなかったりする。Node.js が入っていても、この警告は出る。既定で有効なのは Deno だけだからである。

## `--js-runtimes`: Deno 以外のランタイムを使う

Deno 以外を使うには、`--js-runtimes` で有効にする。

```console
$ yt-dlp --no-js-runtimes --js-runtimes node -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:node] Solving JS challenges using node
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

`[jsc:node]` とあるとおり、Node.js が使われた。

複数のランタイムが有効で、どれも入っているときは、Deno、Node.js、QuickJS、Bun の順で、最初に見つかったものが使われる。`--js-runtimes node` を足すだけでは、Deno が入っていれば Deno が使われ続ける。上の例で `--no-js-runtimes` を先に書いたのは、既定の Deno を外してから Node.js だけを有効にするためである。

ランタイムが PATH にないときは、`--js-runtimes deno:/opt/deno/bin/deno` のように、名前のあとに `:` と場所を書く。実行ファイルのパスでも、それを含むディレクトリでもよい。

毎回書かずに済むよう、設定ファイルに書いておく。

```sh
# ~/.config/yt-dlp/config に書く
--js-runtimes node
```

ランタイムによって、スクリプトに与えられる権限が違う。Deno ではファイルシステムにもネットワークにもアクセスできない状態で実行される。Node.js は一部の権限だけが制限され、Bun は制限がない。YouTube から取得した JavaScript を実行することになるので、制限の強い Deno が勧められている。

## `yt-dlp-ejs` がないとき

`yt-dlp-ejs` は、公式の実行ファイルには同梱されている。pip では `yt-dlp[default]` で一緒に入る。OS のパッケージマネージャーで入れた yt-dlp では、パッケージによって入っていたりいなかったりする。

入っていないとき、または古いときは、`--remote-components` で、yt-dlp が実行時に取得することを許可できる。

| 値 | 取得先 | 使えるランタイム |
|---|---|---|
| `ejs:github` | yt-dlp-ejs の GitHub のリリース | すべて |
| `ejs:npm` | npm | Deno と Bun |

```sh
# ~/.config/yt-dlp/config に書く
--remote-components ejs:github
```

既定では、外部からのスクリプトの取得は許可されていない。

`yt-dlp-ejs` のバージョンは yt-dlp の本体と対になっている。pip で `yt-dlp-ejs` だけを古いまま残すと、yt-dlp はそれを無視する。yt-dlp を更新するときは、`yt-dlp[default]` の形で更新して、両方を一緒に上げる。

## そろっているかを確かめる

`-v` を付けると、何が使える状態かが分かる。

```console
$ yt-dlp -v -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | grep -E 'JS runtimes|Optional libraries|jsc\]'
[debug] Optional libraries: Cryptodome-3.24.2, brotli-1.2.1, certifi-2026.11.20, curl_cffi-0.17.0, mutagen-1.48.1, requests-2.34.2, sqlite3-3.53.1, urllib3-2.8.0, websockets-17.4, yt_dlp_ejs-0.8.0
[debug] JS runtimes: deno-2.9.8
[debug] [youtube] [jsc] JS Challenge Providers: bun (unavailable), deno, node (unavailable), quickjs (unavailable)
```

`Optional libraries` に `yt_dlp_ejs` があり、`JS runtimes` にランタイムの名前とバージョンがあれば、そろっている。三行目の `(unavailable)` は、そのランタイムが有効になっていないか、見つからないことを表す。

## 回数の制限

YouTube は、短い時間に多くの動画を要求する相手を、一時的に拒むようになる。次のエラーがその合図である。

```text
This content isn't available, try again later
```

yt-dlp の wiki によれば、ログインしていない状態での上限は、1 時間におよそ 300 本である。再生リストやチャンネルをまとめて取るときは、`-t sleep` で待ち時間を入れる（[「`-r` / `--sleep-interval`: 速度と間隔を抑える」](../network/rate.md)）。制限にかかったあとは、時間をおくしかない。

## うまくいかないときの順番

YouTube で失敗するようになったら、次の順に確かめる。

1. yt-dlp を更新する。`stable` で直っていなければ `nightly` を試す（[「`yt-dlp` の導入」](../intro/install.md)）。
2. `-v` で、ランタイムと `yt-dlp-ejs` がそろっているかを見る。
3. 警告の文面を読む。足りないものや、試すべきオプションが書かれていることが多い。
4. 回数の制限にかかっていないかを考える。続けて大量に取得したあとなら、時間をおく。
5. ログインが要る動画なら、Cookie を渡す（[「ログインが必要な動画」](../auth/README.md)）。

それでも直らないときに、次の節のクライアントの指定を試す。
