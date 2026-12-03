# `--extractor-args`: クライアントと PO Token を指定する

extractor のなかには、そのサイトだけに通じる細かい設定を持つものがある。一般のオプションにするほどではない設定で、`--extractor-args` を通して渡す。YouTube の extractor はこの設定がいちばん多く、取得に失敗するときの回避策の多くが、ここにある。

ここで説明する設定は YouTube の変更に合わせて頻繁に変わる。既定の動きで取れているあいだは、触らないのがよい。yt-dlp の更新で既定が良いほうに変わっても、設定ファイルに古い指定が残っていると、その恩恵を受けられない。

## 書き方

値は `extractor の名前:引数=値` の形で書く。

```console
$ yt-dlp --extractor-args 'youtube:player_client=android_vr' URL
```

一つの引数に複数の値を渡すときは `,` で、複数の引数を渡すときは `;` で区切る。`;` はシェルにとって特別な文字なので、全体を引用符で囲む。

```console
$ yt-dlp --extractor-args 'youtube:player_client=tv,mweb;skip=hls' URL
```

別の extractor の引数は `--extractor-args` をもう一度書いて渡す。引数の名前の `_` は `-` と書いてもよい。

## YouTube のクライアント

YouTube には、ブラウザー、スマートフォンのアプリ、テレビのアプリなど、いくつもの公式のクライアントがある。yt-dlp はそのどれかのふりをして、動画の情報を要求する。クライアントによって、返ってくる形式の種類と、求められる条件が違う。

最初の例のログにあった次の二行は、`tv_samsung` と `visionos` という二つのクライアントとして情報を取得したことを表している。

```text
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
```

既定では `tv_samsung`、`visionos`、`web` の三つが使われ、得られた形式を合わせたものが `-F` の一覧になる。JavaScript ランタイムがないときは、`tv_samsung` と `web` が外れる。Cookie でログインしているときは、別の組み合わせになる。

`player_client` で、使うクライアントを指定できる。

```console
$ yt-dlp --extractor-args 'youtube:player_client=android_vr' -O '%(formats.:.format_id)l' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
WARNING: [youtube] SkVqJ1SGeL0: android_vr client https formats require a GVS PO Token which was not provided. They will be skipped as they may yield HTTP Error 403. You can manually pass a GVS PO Token for this client with --extractor-args "youtube:po_token=android_vr.gvs+XXX". For more information, refer to  https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide
sb3, sb2, sb1, sb0, 18
```

`android_vr` だけにすると、選べる形式は 360p の `18` だけになった。残りの形式は、警告にある PO Token がないので外された。既定のクライアントが選ばれているのは、いまの YouTube で、追加の準備なしにいちばん多くの形式が取れる組み合わせだからである。

`default` は既定のクライアントを表し、`-` を前に付けると外す指定になる。`player_client=default,-web` は、既定から `web` を外す。既定に一つ足すなら `player_client=default,mweb` と書く。

## PO Token

PO Token（Proof of Origin Token）は、要求が本物のクライアントから来たことを示すために、YouTube が求める値である。公式のクライアントはブラウザーや端末の中の仕組みでこの値を作る。yt-dlp は自分では作れない。

PO Token が要るのにないと、そのクライアントの形式は一覧から外されるか、ダウンロードが `HTTP Error 403` で失敗する。上の `android_vr` の警告がその例である。`web` クライアントだけを指定すると、動画の形式が一つも残らない。

```console
$ yt-dlp --extractor-args 'youtube:player_client=web' -O '%(formats.:.format_id)l' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
WARNING: Only images are available for download. use --list-formats to see them
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
```

PO Token を用意する方法は、yt-dlp の本体にはない。PO Token Provider と呼ばれるプラグインを入れると、yt-dlp が必要なときにプラグインから受け取るようになる。プラグインは yt-dlp のプロジェクトとは別に開発されていて、wiki の [PO Token Guide](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide) に紹介がある。

PO Token は動画ごとに作り直す必要があるので、手で取得して `po_token` の引数で渡す方法は、勧められていない。

既定のクライアントで取れているなら、PO Token のことは考えなくてよい。既定のクライアントで形式が欠けるようになったとき、または wiki が別のクライアントを勧めているときに、プラグインを検討する。

## そのほかの引数

YouTube の extractor の引数のうち、使う場面のありそうなものを挙げる。

| 引数 | 内容 |
|---|---|
| `lang` | 題名や説明文を、指定した言語に翻訳されたもので取得する |
| `skip` | `hls`、`dash`、`translated_subs` のうち、取得を省くもの |
| `comment_sort` | コメントの並び順。`top` か `new` |
| `max_comments` | 取得するコメントの数の上限 |
| `formats` | `missing_pot` で、PO Token がなくて外された形式も一覧に載せる |

`skip=translated_subs` は、自動翻訳の字幕の一覧を取得しなくなる。`--list-subs` の出力が数千行になるのを避けられる。

`lang` は、投稿者が題名の翻訳を用意している動画で働く。

```console
$ yt-dlp --extractor-args 'youtube:lang=ja' -O title URL
```

`youtubetab` は、再生リストとチャンネルの extractor の名前である。`approximate_date` の引数は[「`--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す」](../playlist/flat.md)で使った。

## ほかのサイトの引数

引数を持つ extractor は YouTube だけではない。日本のサイトに関わるものを挙げる。

| extractor | 引数 | 内容 |
|---|---|---|
| `nhkradirulive` | `area` | NHK らじる★らじるの地域。`tokyo`、`osaka` など。既定は `tokyo` |
| `tver` | `backend` | 使う API。`streaks`（既定）か `brightcove` |
| `niconicochannelplus` | `max_comments` | 取得するコメントの数の上限。既定は 120 |
| `generic` | `impersonate` | 最初のページの取得で、ブラウザーの通信の特徴をまねる |

引数の一覧は yt-dlp の README の EXTRACTOR ARGUMENTS の節にある。これらの引数は予告なく変わったり、なくなったりする。

## プラグイン

yt-dlp は extractor と後処理をプラグインとして足せる。PO Token Provider もこの仕組みを使っている。プラグインは Python のパッケージで、次のどちらかの方法で入れる。

- pip で入れる。yt-dlp と同じ Python の環境に入れる。
- 設定のディレクトリに置く。`~/.config/yt-dlp/plugins/パッケージ名/yt_dlp_plugins/` の下に、プラグインのファイルを置く。

読み込まれたプラグインは、`-v` の出力で確かめられる。

**プラグインは、使っていなくても、入っているだけで、すべて読み込まれて実行される。yt-dlp はプラグインの中身を何も確かめない。** 信頼できる作者のものだけを入れる。環境変数 `YTDLP_NO_PLUGINS` に何か値を設定すると、プラグインをすべて読み込まなくなる。
