# `-codecs` / `-formats` / `-h`: 使える機能を調べる

解説どおりに `-c:v libx265` と書いたのに、`Unknown encoder 'libx265'` と言われて止まる。打ち間違いでなければ、手元の `ffmpeg` が libx265 を有効にせずにビルドされている。`ffmpeg` で使える機能はビルドによって違うので、何が使えるかは手元の `ffmpeg` に聞くのが確実である。

## `-codecs` / `-encoders` / `-decoders`: コーデックを調べる

`-codecs` は、読み書きできるコーデックの一覧を表示する。500 行を超えるので、`grep` で絞る。

```console
$ ffmpeg -hide_banner -codecs | grep -E " (h264|hevc|av1|aac|opus) "
 DEV.LS av1                  Alliance for Open Media AV1 (decoders: libdav1d libaom-av1 av1) (encoders: libaom-av1 libsvtav1)
 DEV.LS h264                 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (decoders: h264 h264_v4l2m2m) (encoders: libx264 libx264rgb h264_v4l2m2m)
 DEV.LS hevc                 H.265 / HEVC (High Efficiency Video Coding) (decoders: hevc hevc_v4l2m2m) (encoders: libx265 hevc_v4l2m2m)
 DEA.L. aac                  AAC (Advanced Audio Coding) (decoders: aac aac_fixed)
 DEAIL. opus                 Opus (Opus Interactive Audio Codec) (decoders: opus libopus) (encoders: opus libopus)
```

左端の文字がそのコーデックでできることを示す。1 文字めの `D` はデコードできること、2 文字めの `E` はエンコードできること、3 文字めは種類（`V` が映像、`A` が音声、`S` が字幕）である。行の終わりの括弧には、使えるデコーダーとエンコーダーの名前が並ぶ。`-c:v` に渡すのは、この括弧の中の名前である。

`encoders:` の括弧がない行は、コーデックと同じ名前のエンコーダーが一つだけあることを示す。`aac` がそうで、`-c:a aac` と書く。

エンコーダーだけを見たいときは `-encoders` を使う。

```console
$ ffmpeg -hide_banner -encoders | grep -E "264|aac"
 V....D libx264              libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (codec h264)
 V....D libx264rgb           libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 RGB (codec h264)
 V..... h264_v4l2m2m         V4L2 mem2mem H.264 encoder wrapper (codec h264)
 A....D aac                  AAC (Advanced Audio Coding)
```

`libx264` の行がなければ、その `ffmpeg` では H.264 にエンコードできない。別のビルドを入れることになる。

## `-formats` / `-muxers` / `-demuxers`: コンテナを調べる

`-formats` は、読み書きできるコンテナの一覧を表示する。`D` が読めること、`E` が書けることを示す。

```console
$ ffmpeg -hide_banner -formats | grep -E " (mp4|matroska|webm|mov,mp4.*) "
  E  matroska        Matroska
 D   mov,mp4,m4a,3gp,3g2,mj2 QuickTime / MOV
  E  mp4             MP4 (MPEG-4 Part 14)
  E  webm            WebM
```

ここに出てくる名前が `-f` に渡す名前である。Matroska は拡張子が `.mkv` だが、`-f` には `matroska` と書く。

## `-filters`: フィルターを調べる

```console
$ ffmpeg -hide_banner -filters | grep -E " (scale|overlay|volume) "
 T. volume            A->A       Change input volume.
 TS overlay           VV->V      Overlay a video source on top of the input.
 .. scale             V->V       Scale the input video size and/or convert the image format.
 .. showvolume        A->V       Convert input audio volume to video output.
```

3 列めが入力と出力の種類を示す。`V->V` は映像を一本受け取って映像を一本返すフィルター、`A->A` は音声のフィルターである。`overlay` の `VV->V` は映像を二本受け取って一本にまとめることを表す。

## `-h`: オプションを調べる

エンコーダーやフィルターは、それぞれが独自のオプションを持つ。`-h` に種類と名前を渡すと、そのオプションの一覧が表示される。

```console
$ ffmpeg -hide_banner -h encoder=aac
Encoder aac [AAC (Advanced Audio Coding)]:
    General capabilities: dr1 delay small
    Threading capabilities: none
    Supported sample rates: 96000 88200 64000 48000 44100 32000 24000 22050 16000 12000 11025 8000 7350
    Supported sample formats: fltp
AAC encoder AVOptions:
  -aac_coder         <int>        E...A...... Coding algorithm (from 0 to 2) (default nmr)
     twoloop         0            E...A...... Two loop searching method
     fast            1            E...A...... Fast search
     nmr             2            E...A...... Noise-to-mask ratio scalefactor trellis
  -aac_ms            <boolean>    E...A...... Force M/S stereo coding (default auto)
  -aac_is            <boolean>    E...A...... Intensity stereo coding (default true)
  -aac_pns           <boolean>    E...A...... Perceptual noise substitution (default true)
  -aac_tns           <boolean>    E...A...... Temporal noise shaping (default true)
  -aac_pce           <boolean>    E...A...... Forces the use of PCEs (default false)
  -aac_rc            <int>        E...A...... Rate-control mode (NMR coder) (from 0 to 1) (default cbr)
     cbr             0            E...A...... Constant bitrate (corridor + leaky bucket)
     abr             1            E...A...... Average bitrate (constant-quality target, slow rate servo)
  -aac_nmr_speed     <int>        E...A...... NMR coder speed level: 0 = slowest/best, higher trades quality for speed (from 0 to 4) (default 0)
  -aac_allow_71wide  <boolean>    E...A...... Allow non-PCE use of 7.1(wide) channel layout (default false)


Exiting with exit code 0
```

エンコーダーが受け付けるサンプリング周波数、オプションの名前と型、既定値が分かる。指定できる種類は次のとおりである。

| 書き方 | 表示されるもの |
|---|---|
| `-h encoder=libx264` | エンコーダーのオプションと、受け付けるピクセルフォーマット |
| `-h decoder=h264` | デコーダーのオプション |
| `-h muxer=mp4` | 書き出すコンテナのオプションと、既定のコーデック |
| `-h demuxer=concat` | 読み込むコンテナのオプション |
| `-h filter=scale` | フィルターのオプション |

`-h muxer=` は、コーデックを指定しなかったときに何が選ばれるかを調べるのにも使える。

```console
$ ffmpeg -hide_banner -h muxer=webm | head -6
Muxer webm [WebM]:
    Common extensions: webm.
    Mime type: video/webm.
    Default video codec: vp9.
    Default audio codec: opus.
    Default subtitle codec: webvtt.
```

`ffmpeg` 自体のオプションは、`-h` だけで基本のものが、`-h long` でより多くのものが表示される。`-h full` はすべてのエンコーダーとコンテナのオプションまで含むので、1 万行を超える。ファイルに保存して検索するのに向いている。

## そのほかの一覧

| オプション | 一覧の内容 |
|---|---|
| `-pix_fmts` | ピクセルフォーマット |
| `-sample_fmts` | 音声のサンプルの形式 |
| `-layouts` | チャンネルの配置 |
| `-colors` | 色の名前 |
| `-hwaccels` | ハードウェアデコードの方式 |
| `-protocols` | 読み書きできるプロトコル |
| `-bsfs` | ビットストリームフィルター |
