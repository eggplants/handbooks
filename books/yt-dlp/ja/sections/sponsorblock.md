# `--sponsorblock-mark` / `--sponsorblock-remove`: スポンサー区間を扱う

動画の途中に入るスポンサーの紹介、冒頭の挨拶、最後のチャンネル登録のお願い。こうした区間は動画サイトのチャプターには載っていない。[SponsorBlock](https://sponsor.ajay.app) は、視聴者が「何分何秒から何秒まではスポンサーの紹介」といった区間を登録して共有するサービスである。yt-dlp はこのデータベースに問い合わせ、区間をチャプターにしたり、動画から取り除いたりできる。

対応しているのは YouTube の動画だけである。区間は視聴者が登録したものなので、再生数の少ない動画には登録がないことが多く、登録された時間が正確とも限らない。

## `--sponsorblock-mark`: 区間をチャプターにする

`--sponsorblock-mark` は、SponsorBlock の区間をチャプターとして動画に埋め込む。動画は削らないので、まず何が登録されているかを確かめるのに向いている。

```console
$ yt-dlp -f 18 --sponsorblock-mark all 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[SponsorBlock] Fetching SponsorBlock segments
[SponsorBlock] Found 2 segments in the SponsorBlock database
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:01 at 21.78MiB/s
[Metadata] Adding metadata to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
```

この動画には二つの区間が登録されていた。埋め込まれたチャプターを ffprobe で見る。

```console
$ ffprobe -v error -show_entries chapter=start_time,end_time:chapter_tags=title -of csv=p=0 *.mp4
0.000000,3.891000,[SponsorBlock]: Intermission/Intro Animation
3.891000,74.000000,Arrival at the forest
74.000000,154.000000,Campsite disruption
154.000000,196.000000,Discovery of the sprites
196.000000,261.000000,Forest defenders appear
261.000000,478.000000,Nature fights back
478.000000,554.000000,Restoring balance
554.000000,621.377000,Credits
621.377000,630.000000,[SponsorBlock]: Endcards/Credits
```

もとの七つのチャプターの前後に、`[SponsorBlock]:` で始まるチャプターが足された。先頭の約 4 秒がイントロのアニメーション、最後の約 9 秒がエンドカードとして登録されている。SponsorBlock の区間と重なるもとのチャプターは、重ならないように縮められている。

チャプターの題名の形は `--sponsorblock-chapter-title` で変えられる。既定は `[SponsorBlock]: %(category_names)l` である。

## カテゴリ

区間にはカテゴリが付いている。オプションの値には対象にするカテゴリを `,` で区切って渡す。

| カテゴリ | 内容 |
|---|---|
| `sponsor` | スポンサーの紹介 |
| `selfpromo` | 自分の商品やチャンネルの宣伝 |
| `interaction` | チャンネル登録や高評価のお願い |
| `intro` | イントロのアニメーション |
| `outro` | エンドカードやクレジット |
| `preview` | 次回予告や、これまでのあらすじ |
| `hook` | 冒頭の、あとの場面の先出し |
| `filler` | 本筋と関係のない雑談 |
| `music_offtopic` | 音楽動画の、音楽でない部分 |
| `poi_highlight` | 動画の見どころの一点 |
| `chapter` | 視聴者が登録したチャプター |

`all` はすべてを表し、`-` を前に付けるとそのカテゴリを除く。`all,-preview` は、次回予告を除くすべてである。`default` は、`--sponsorblock-mark` では `all` と同じで、`--sponsorblock-remove` では `all,-filler` と同じになる。`poi_highlight` と `chapter` は区間を削る対象にはできないので、`--sponsorblock-remove` には指定できない。

## `--sponsorblock-remove`: 区間を取り除く

`--sponsorblock-remove` は、指定したカテゴリの区間を動画から切り取る。

```console
$ yt-dlp -f 18 --sponsorblock-remove intro,outro 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[SponsorBlock] Fetching SponsorBlock segments
[SponsorBlock] Found 2 segments in the SponsorBlock database
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 5.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 34.30MiB/s
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
621.458333
```

もとの長さは 630 秒で、登録された区間は合わせて約 12.5 秒ある。ところが、できた動画は 621.5 秒で、8.5 秒ほどしか短くなっていない。**データを作り直さずに切れるのはキーフレームの位置だけなので、区間の一部が残る。** 3.9 秒しかない先頭の区間は、ほとんど削られていない。

登録された時間どおりに切るには `--force-keyframes-at-cuts` を付ける。映像を作り直すので、時間がかかる。

同じカテゴリを `--sponsorblock-mark` と `--sponsorblock-remove` の両方に指定すると、取り除くほうが優先される。スポンサーの紹介は削り、それ以外は印だけ付ける、という使い方ができる。

```console
$ yt-dlp --sponsorblock-remove sponsor,selfpromo --sponsorblock-mark all URL
```

## 設定ファイルに書くとき

SponsorBlock のオプションを設定ファイルに書いておくと、YouTube の動画すべてに適用される。動画ごとに SponsorBlock のサーバーへの問い合わせが一回増える。特定の実行だけ無効にするには `--no-sponsorblock` を付ける。

問い合わせ先は `--sponsorblock-api` で変えられる。既定は `https://sponsor.ajay.app` である。
