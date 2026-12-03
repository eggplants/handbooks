# `--merge-output-format` / `--remux-video` / `--recode-video`: コンテナを決める

最初の例でできたファイルは `webm` だった。`mp4` が欲しかったのに、と思った人は多いはずである。動画ファイルの拡張子はコンテナと呼ばれる入れ物の種類を表す。中に入る映像と音声のデータ（コーデック）とは別のもので、入れ物によって、入れられるコーデックが決まっている。yt-dlp が `webm` を選んだのは、選ばれた映像と音声の組み合わせが `webm` に入るものだったからである。

## まとめるときの拡張子の決まり方

映像と音声をまとめるとき、yt-dlp は二つのコーデックを見て、次の順でコンテナを決める。

1. 映像も音声も `mp4` に入れられるコーデック（H.264、H.265、AV1、AAC など）なら `mp4`
2. 映像も音声も `webm` に入れられるコーデック（VP8、VP9、AV1、Opus、Vorbis）なら `webm`
3. もとの二つのファイルの拡張子が同じ系統（`mp4` と `m4a`、`webm` と `webm`）なら、その拡張子
4. どれでもなければ `mkv`

既定で選ばれた `399+251` は AV1 と Opus の組み合わせで、2 にあたる。H.264 の映像と Opus の音声のように、`mp4` にも `webm` にも収まらない組み合わせは `mkv` になる。`mkv` はほとんどのコーデックを入れられる。

したがって、拡張子を変える方法は二つある。入れ物に合うコーデックの形式を選ぶか、入れ物のほうを指定するかである。

## 形式の選び方で `mp4` にする

`mp4` に収まるコーデックを選べば、まとめた結果は `mp4` になる。[「`-S`: 「最良」の基準を並べ替える」](sort.md)で見た `-S ext` は、`mp4` の映像と `m4a` の音声を優先する。

```console
$ yt-dlp -S ext -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+140 1920x1080 mp4
```

映像は AV1 のままなので、AV1 を再生できない機器では、拡張子が `mp4` でも再生できない。機器を選ばないファイルが欲しいなら、コーデックも H.264 と AAC にする。プリセットの `-t mp4` がその指定である。

```console
$ yt-dlp -t mp4 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

H.264 は AV1 より圧縮の効率が低いので、同じ解像度でもファイルは大きくなる。この動画では、映像が 22.86 MiB から 35.84 MiB に増える。

## `--merge-output-format`: まとめるときのコンテナを指定する

`--merge-output-format` は、まとめるときに使ってよいコンテナを指定する。

```console
$ yt-dlp -S res:720 --merge-output-format mkv -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
398+251 1280x720 mkv
```

指定できるのは `avi`、`flv`、`mkv`、`mov`、`mp4`、`webm` で、`mp4/mkv` のように `/` で区切って優先順を書ける。`mp4/mkv` は、`mp4` に入る組み合わせなら `mp4`、入らなければ `mkv` にする。

**このオプションは、まとめる処理があるときにしか働かない。** 映像と音声が一つになった形式を取得したときは、もとの拡張子のままになる。また、形式の選び方は変えない。`--merge-output-format mp4` だけを付けても、選ばれるのは AV1 と Opus のままで、Opus の入った `mp4` ができる。

## `--remux-video`: できたファイルを入れ直す

`--remux-video` は、ダウンロードとまとめが終わったあとに、ファイルを別のコンテナに入れ直す。まとめる処理がなかったときにも働く。

```console
$ yt-dlp -f 18 --remux-video mkv 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 17.22MiB/s
[VideoRemuxer] Remuxing video from mp4 to mkv; Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mkv
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4 (pass -k to keep)
```

入れ直すだけで、映像と音声のデータは作り直さない。そのため速く、画質も変わらない。ただし、入れ先のコンテナがそのコーデックを受け付けなければ失敗する。

`aac>m4a/mov>mp4/mkv` のように、もとの拡張子ごとの規則を書ける。これは、`aac` は `m4a` に、`mov` は `mp4` に、それ以外は `mkv` に入れ直す、と読む。

## `--recode-video`: 映像と音声を作り直す

`--recode-video` は、指定した形式になるように、映像と音声を ffmpeg で作り直す。

```console
$ yt-dlp -f 18 --recode-video webm 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

出力には `[VideoRemuxer]` の代わりに `[VideoConvertor] Converting video from mp4 to webm` の行が出る。

どんな組み合わせからでも目的の形式にできるが、動画の長さに応じた時間がかかり、画質も少し落ちる。欲しいコーデックの形式がサイトに用意されているなら、作り直すより、その形式を選ぶほうがよい。`--recode-video` は、選べる形式に欲しいものがないときの最後の手段である。

三つのオプションの違いをまとめる。

| オプション | 働く場面 | データの作り直し |
|---|---|---|
| `--merge-output-format` | 映像と音声をまとめるとき | しない |
| `--remux-video` | ダウンロードのあと。拡張子が違うとき | しない |
| `--recode-video` | ダウンロードのあと。拡張子が違うとき | する |

ffmpeg に渡す引数を細かく変えたいときは、`--postprocessor-args`（`--ppa`）を使う。`--ppa "Merger:-movflags +faststart"` のように、後処理の名前と引数を `:` で区切って渡す。
