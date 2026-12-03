# `-show_entries` / `-of`: 必要な項目だけを取り出す

シェルスクリプトで動画の長さを変数に入れたい。`-show_format` の出力から `grep` と `cut` で切り出すこともできるが、`ffprobe` に最初から必要な値だけを出させるほうが確実である。何を出すかを `-show_entries` で、どんな形で出すかを `-of` で決める。

## `-show_entries`: 項目を選ぶ

`-show_entries` には「階層の名前=項目の名前」を渡す。項目は `,` で、階層は `:` で区切る。

```console
$ ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height input.mp4
[STREAM]
codec_name=h264
width=1280
height=720
[/STREAM]
[STREAM]
codec_name=aac
[/STREAM]
[FORMAT]
duration=10.000000
size=4069123
[/FORMAT]
```

階層の名前は `format`、`stream`、`packet`、`frame` である。項目の名前は `-show_format` や `-show_streams` で表示される `名前=値` の、左側の名前をそのまま使う。

タグは `format_tags` と `stream_tags` で、印は `stream_disposition` で選ぶ。

```console
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default movie.mkv
[STREAM]
index=0
codec_type=video
DISPOSITION:default=1
[/STREAM]
[STREAM]
index=1
codec_type=audio
DISPOSITION:default=1
TAG:language=jpn
[/STREAM]
[STREAM]
index=2
codec_type=audio
DISPOSITION:default=0
TAG:language=eng
[/STREAM]
[STREAM]
index=3
codec_type=subtitle
DISPOSITION:default=0
TAG:language=jpn
[/STREAM]
```

## `-select_streams`: ストリームを選ぶ

映像の情報だけが欲しいときは、`-select_streams` にストリーム指定子を渡す。`v:0` は最初の映像である。

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height input.mp4
[STREAM]
codec_name=h264
width=1280
height=720
[/STREAM]
```

## `-of`: 出力の形式を決める

`-of` で出力の形式を選ぶ。`-output_format` の短い書き方である。

| 形式 | 形 |
|---|---|
| `default` | `[STREAM]` で囲んだ `名前=値` の行 |
| `csv` | コンマ区切りの一行 |
| `flat` | `streams.stream.0.width=1280` のような、階層を `.` でつないだ行 |
| `json` | JSON |
| `xml` | XML |

形式ごとのオプションは形式の名前のあとに `=` を付けて、`:` で区切って並べる。

### 値を一つだけ取り出す

`default` の形式で、囲みの行を消す `noprint_wrappers=1` と、名前を消す `nokey=1` を指定すると、値だけが残る。それぞれ `nw=1`、`nk=1` と短く書ける。

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4
10.000000
```

シェルの変数に入れるなら、次のように書く。

```console
$ duration=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4); echo "$duration 秒"
10.000000 秒
```

### 複数の値を一行に並べる

`csv` の形式は値を一行に並べる。`p=0` は、行の先頭に付く階層の名前を消す。`s=x` のように区切り文字を変えられるので、解像度を `1280x720` の形で取り出せる。

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x input.mp4
1280x720
```

**値は `-show_entries` に書いた順ではなく、`ffprobe` が決めた順に並ぶ。** `stream=height,width` と書いても、出力は幅、高さの順である。

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=height,width -of csv=p=0:s=x input.mp4
1280x720
```

順番を取り違えたくないときは、名前の付く `default=nw=1` か、次の JSON を使う。

### JSON で受け取る

項目が多いときや、ほかのプログラムに渡すときは、JSON が扱いやすい。

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,r_frame_rate -of json input.mp4
{
    "streams": [
        {
            "codec_name": "h264",
            "width": 1280,
            "height": 720,
            "r_frame_rate": "30/1"
        }
    ]
}
```

`jq` と組み合わせると、条件を付けて取り出せる。`jq` は、JSON から値を選び出すコマンドである。次の例はすべての情報を JSON で出力させ、映像のストリームから解像度とコーデックを取り出す。

```console
$ ffprobe -v error -show_format -show_streams -of json input.mp4 | jq -r '.streams[] | select(.codec_type=="video") | "\(.width)x\(.height) \(.codec_name)"'
1280x720 h264
```

## 読みやすい単位で表示する

値は既定では秒、バイト、ビット毎秒の数値で出力される。人が読むときは、単位を付けられる。

```console
$ ffprobe -v error -show_entries format=duration,size,bit_rate -sexagesimal -unit -prefix -of default=nw=1 input.mp4
duration=0:00:10.000000
size=4.069123 Mbyte
bit_rate=3.255298 Mbit/s
```

`-sexagesimal` は時間を `時:分:秒` の形に、`-unit` は単位を付け、`-prefix` は M や K を付けて桁をそろえる。三つをまとめた `-pretty` もある。スクリプトで数値として使うときは、付けないでおく。

## よく使う項目

| 項目 | 内容 |
|---|---|
| `format=duration` | 長さ（秒） |
| `format=size` | ファイルの大きさ（バイト） |
| `format=bit_rate` | 全体のビットレート（ビット毎秒） |
| `format=format_name` | コンテナの形式 |
| `stream=codec_name` | コーデック |
| `stream=codec_type` | 種類（`video`、`audio`、`subtitle`） |
| `stream=width,height` | 解像度 |
| `stream=pix_fmt` | ピクセルフォーマット |
| `stream=r_frame_rate` | フレームレート。`30/1` のような分数で表示される |
| `stream=sample_rate,channels` | サンプリング周波数とチャンネル数 |
| `stream=nb_frames` | フレームの数。コンテナが記録していなければ `N/A` |

## エラーのとき

`ffprobe` は、ファイルを読めなければ 0 以外の終了コードを返す。壊れたファイルを見つけるのに使える。

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 missing.mp4; echo "exit=$?"
missing.mp4: No such file or directory
exit=1
```
