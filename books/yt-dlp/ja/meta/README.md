# 字幕とメタデータ

動画のページには、動画そのもののほかにも情報がある。字幕、サムネイル、説明文、チャプター、投稿者や投稿日。保存した動画をあとで探したり、プレーヤーで快適に見たりするには、こうした情報も一緒に残しておきたい。

残し方は二通りある。

![付随する情報は、動画の隣に別のファイルとして書き出すか、動画ファイルの中に埋め込む](../images/sidecar-embed.svg)

一つは、動画の隣に別のファイルとして書き出す方法である。オプションの名前は `--write-` で始まる。

```console
$ yt-dlp --skip-download --write-thumbnail --write-description --write-info-json 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[info] Writing video description to: Caminandes 3： Llamigos [SkVqJ1SGeL0].description
[info] Downloading video thumbnail 41 ...
[info] Writing video thumbnail 41 to: Caminandes 3： Llamigos [SkVqJ1SGeL0].webp
[info] Writing video metadata as JSON to: Caminandes 3： Llamigos [SkVqJ1SGeL0].info.json
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].description
Caminandes 3： Llamigos [SkVqJ1SGeL0].info.json
Caminandes 3： Llamigos [SkVqJ1SGeL0].webp
```

`--skip-download` を付けたので、動画はダウンロードせず、付随するファイルだけを書き出している。ファイルは動画と同じ名前で、拡張子だけが違う。

もう一つは、動画ファイルの中に埋め込む方法である。オプションの名前は `--embed-` で始まる。ファイルが一つで済み、移動やコピーで情報がはぐれない。そのかわり、埋め込めるかどうかはコンテナの種類に左右され、埋め込みには ffmpeg が要る。

| 情報 | 書き出す | 埋め込む |
|---|---|---|
| 字幕 | `--write-subs` | `--embed-subs` |
| サムネイル | `--write-thumbnail` | `--embed-thumbnail` |
| 題名や投稿者などのタグ | | `--embed-metadata` |
| チャプター | | `--embed-chapters` |
| 説明文 | `--write-description` | `--embed-metadata` に含まれる |
| すべての情報（JSON） | `--write-info-json` | `--embed-info-json` |

どちらの方法でも、もとになるのは抽出で得た情報である。その情報は、使う前に書き換えることもできる。
