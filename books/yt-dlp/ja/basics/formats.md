# `-F` / `-f`: 形式を一覧して選ぶ

何も指定しなければいちばんよい形式が選ばれる。しかし、いつもそれが欲しいとは限らない。スマートフォンで見るなら 720p で足りるし、通信量を抑えたいこともある。動画サイトは一本の動画を、解像度やコーデックの違う何十もの形式で用意している。そのなかのどれを取るかを決めるのが `-f` で、選択肢を見せるのが `-F` である。

## `-F`: 形式を一覧する

`-F`（`--list-formats`）を付けると、ダウンロードはせずに、選べる形式を表にして表示する。

```console
$ yt-dlp -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] Available formats for SkVqJ1SGeL0:
ID      EXT   RESOLUTION FPS CH |   FILESIZE   TBR PROTO | VCODEC          VBR ACODEC      ABR ASR MORE INFO
------------------------------------------------------------------------------------------------------------------------------
sb3     mhtml 48x27        1    |                  mhtml | images                                  storyboard
...
233     mp4   audio only        |                  m3u8  | audio only          unknown             [en] Default, low
...
140     m4a   audio only      2 |    2.32MiB  130k https | audio only          mp4a.40.2  130k 44k [en] medium, m4a_dash
251     webm  audio only      2 |    2.36MiB  132k https | audio only          opus       132k 48k [en] medium, webm_dash
...
18      mp4   640x360     24  2 | ≈  6.42MiB  359k https | avc1.42001E         mp4a.40.2       44k [en] 360p
...
232     mp4   1280x720    24    | ~ 27.97MiB 1564k m3u8  | avc1.4D401F   1564k video only
136     mp4   1280x720    24    |   11.05MiB  618k https | avc1.4D401F    618k video only          720p, mp4_dash
247     webm  1280x720    24    |   16.05MiB  898k https | vp9            898k video only          720p, webm_dash
398     mp4   1280x720    24    |   12.80MiB  716k https | av01.0.05M.08  716k video only          720p, mp4_dash
...
137     mp4   1920x1080   24    |   35.84MiB 2004k https | avc1.640028   2004k video only          1080p, mp4_dash
248     webm  1920x1080   24    |   26.44MiB 1478k https | vp9           1478k video only          1080p, webm_dash
399     mp4   1920x1080   24    |   22.86MiB 1278k https | av01.0.08M.08 1278k video only          1080p, mp4_dash
```

この動画には 48 の形式があり、ここでは一部だけを載せた。一行が一つの形式で、下にあるものほど品質がよいと判定されている。主な列の意味は次のとおりである。

| 列 | 内容 |
|---|---|
| `ID` | 形式の ID。`-f` で指定するときに使う |
| `EXT` | 拡張子。コンテナの種類を表す |
| `RESOLUTION` | 解像度。音声だけの形式は `audio only` |
| `FILESIZE` | ファイルサイズ。`≈` はサイトが示した概算、`~` は yt-dlp がビットレートと長さから計算した値 |
| `TBR` | 映像と音声を合わせた平均ビットレート（kbps） |
| `PROTO` | 取得の方法。`https` は一つのファイル、`m3u8` は細切れの断片を順に取得する HLS |
| `VCODEC` | 映像のコーデック。`avc1` は H.264、`vp9` と `vp09` は VP9、`av01` は AV1 |
| `ACODEC` | 音声のコーデック。`mp4a` は AAC |

表は三つの種類の形式でできている。

![映像だけの形式と音声だけの形式を別々に取得して、一つのファイルにまとめる](../images/merge.svg)

- 音声だけの形式。`RESOLUTION` が `audio only` の行で、`VCODEC` も `audio only` になっている。
- 映像だけの形式。`ACODEC` が `video only` の行である。高い解像度はこの種類にしかない。
- 映像と音声が一つになった形式。この動画では `18`（360p）だけである。

1080p の動画が欲しければ、映像だけの形式と音声だけの形式を一つずつ取得して、まとめるしかない。最初の例で `399+251` が選ばれたのは、この組み合わせである。`sb0` から `sb3` はシークバーに出るプレビュー画像（storyboard）で、動画ではない。

## `-f`: ID で形式を指定する

`-f`（`--format`）に ID を渡すと、その形式を取得する。

```console
$ yt-dlp -f 18 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 9.80MiB/s
```

`18` は映像と音声が一つになっているので、まとめる処理はない。

二つの ID を `+` でつなぐと、両方を取得してまとめる。次の例では 720p の H.264 の映像（`136`）と AAC の音声（`140`）を組み合わせている。

```console
$ yt-dlp -f 136+140 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 136+140
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f136.mp4
[download] 100% of   11.05MiB in 00:00:00 at 23.53MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f140.m4a
[download] 100% of    2.32MiB in 00:00:00 at 42.05MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4"
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f136.mp4 (pass -k to keep)
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f140.m4a (pass -k to keep)
```

H.264 と AAC の組み合わせは `mp4` にまとまり、古い機器やソフトウェアでも再生しやすい。

## ID を使わずに選ぶ

ID は動画ごと、サイトごとに違う。別の動画には `136` がないかもしれないので、ID を直接書く方法は再生リストや設定ファイルには向かない。yt-dlp には、ID の代わりに条件で選ぶ方法が二つある。

一つは `-S` で、「最良」の基準を変える。次のコマンドは 720p 以下でいちばんよい形式を選ぶ。

```console
$ yt-dlp -S res:720 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

もう一つは `-f` に条件を書く方法で、`-f 'bv*[height<=720]+ba'` のように書く。どちらも[「形式の選択」](../format/README.md)の章で説明する。日々の用途なら、`-S res:720` のような短い指定を覚えておけば足りる。
