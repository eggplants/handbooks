# ウェブ向けの MP4 を作る

画面を録画したファイルや、編集ソフトから書き出したファイルを、ウェブページに載せたい。どのブラウザーでも、スマートフォンでも再生できて、読み込みながら再生が始まり、大きすぎないファイルにしたい。

例として、4K で録画した `recording.mkv` を変換する。

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height -of default=nw=1 recording.mkv
codec_name=h264
profile=High 4:4:4 Predictive
width=3840
height=2160
pix_fmt=yuv444p
```

コーデックは H.264 だが、ピクセルフォーマットが `yuv444p` で、プロファイルが `High 4:4:4 Predictive` になっている。このままでは、再生できない機器が多い。

## 一行で変換する

```console
$ ffmpeg -v error -i recording.mkv -vf "scale='min(1920,iw)':-2" -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart web.mp4
$ ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height -of default=nw=1 web.mp4
codec_name=h264
profile=High
width=1920
height=1080
pix_fmt=yuv420p
codec_name=aac
profile=LC
$ ls -sh recording.mkv web.mp4
 25M recording.mkv
772K web.mp4
```

オプションはそれぞれ一つずつ役割を持っている。

| オプション | 役割 |
|---|---|
| `-vf "scale='min(1920,iw)':-2"` | 幅が 1920 を超えていれば 1920 に縮める。超えていなければそのまま |
| `-c:v libx264` | どこでも再生できる H.264 にする |
| `-crf 23` | 品質を決める。大きすぎれば 26、粗ければ 20 を試す |
| `-preset slow` | 時間をかけて小さくする。一度作れば何度も配るファイルなので、遅くてよい |
| `-pix_fmt yuv420p` | 機器が対応しているピクセルフォーマットにする |
| `-c:a aac -b:a 128k` | 音声を AAC にする |
| `-movflags +faststart` | 読み込みながら再生を始められるようにする |

`scale` の幅に書いた `min(1920,iw)` は 1920 と入力の幅の小さいほうを選ぶ式である。式に `,` を含むので、`'` で囲んでいる。小さい動画を無理に拡大しないための書き方で、どんな入力にも同じコマンドを使える。

それぞれの詳しい説明は[「`libx264` / `libx265`: `-crf` と `-preset` で品質を決める」](../video/x264.md)と[「`-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする」](../video/compat.md)にある。

## 音声がないとき

音声のない動画でも、このコマンドはそのまま使える。`-c:a` と `-b:a` は、音声のストリームがなければ何もしない。逆に、音声を入れたくないときは `-c:a aac -b:a 128k` を `-an` に替える。

## ポスター画像を作る

`<video>` 要素は、再生が始まるまで表示しておく画像を `poster` 属性で指定できる。動画の 1 秒めを切り出して、ポスターにする。

```console
$ ffmpeg -v error -ss 1 -i web.mp4 -frames:v 1 -update 1 -q:v 3 poster.jpg
```

HTML は次のようになる。

```html
<video src="web.mp4" poster="poster.jpg" controls preload="metadata"></video>
```

## さらに小さくしたいとき

H.264 で足りなければ、同じ動画を AV1 でも用意して、対応するブラウザーにはそちらを渡す方法がある。

```console
$ ffmpeg -v error -i recording.mkv -vf "scale='min(1920,iw)':-2" -c:v libsvtav1 -crf 32 -preset 6 -pix_fmt yuv420p -c:a libopus -b:a 96k web.webm 2>/dev/null
$ ls -sh web.mp4 web.webm
772K web.mp4
592K web.webm
```

`<video>` 要素の中に `<source>` 要素を並べると、ブラウザーは上から順に、再生できる最初のものを選ぶ。

```html
<video poster="poster.jpg" controls preload="metadata">
  <source src="web.webm" type="video/webm">
  <source src="web.mp4" type="video/mp4">
</video>
```
