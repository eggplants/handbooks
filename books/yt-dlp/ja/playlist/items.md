# `-I`: 再生リストの一部だけを取る

再生リストの何番目を取るかが分かっているなら、`-I`（`--playlist-items`）で番号を指定する。番号での絞り込みは一覧だけで判定できるので、選ばれなかった動画にはアクセスしない。数百本ある再生リストから数本を取るときに、いちばん速い方法である。

この節の例に使う再生リストには、次の 18 本が入っている。

```console
$ yt-dlp --flat-playlist --print '%(playlist_index)s %(id)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 39h7ZJbRcsw 1:22 OVERGROWN - Blender Feature Film (Teaser)
02 l5OZu-IrXpw 6:31 SINGULARITY - Painterly Space Adventure
03 nV_awXI9XJY 4:21 Project Gold - Blender Stylized Rendering Showcase
04 u9lj-c29dxI 3:58 WING IT! - Blender Open Movie
05 UXqq0ZvbOnk 4:23 CHARGE - Blender Open Movie
06 _cMxraX_5RE 10:30 Sprite Fright - Blender Open Movie
07 PVGeM40dABA 3:05 Coffee Run - Blender Open Movie
08 WhWc3b3KhnY 7:45 Spring - Blender Open Movie
09 apiu3pTIwuY 1:01 The Daily Dweebs - 8K UHD Stereoscopic 3D
10 mN0zPOpADL4 3:52 Agent 327: Operation Barbershop
11 SkVqJ1SGeL0 2:31 Caminandes 3: Llamigos
12 lqiN98z6Dak 3:14 Glass Half - Blender animated cartoon
13 Y-rmzh0PI3c 12:11 Cosmos Laundromat - First Cycle. Official Blender Foundation release.
14 Z4C82eyhwgU 2:27 "Caminandes 2: Gran Dillama" - Blender Animated Short
15 R6MlUcmOul8 12:15 Tears of Steel - Blender VFX Open Movie
16 eRsGyueVLvQ 14:48 Sintel - Open Movie by Blender Foundation
17 YE7VzlLtp-4 9:57 Big Buck Bunny
18 TLkA0RELQ1g 10:55 Elephants Dream
```

一覧に出る長さは、動画ごとの抽出で得られる値と 1 秒ずれることがある。

## 番号と範囲

`-I` には番号か範囲を `,` で区切って渡す。番号は 1 から始まる。

```console
$ yt-dlp --flat-playlist -I 1:3,9,-2: --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 OVERGROWN - Blender Feature Film (Teaser)
02 SINGULARITY - Painterly Space Adventure
03 Project Gold - Blender Stylized Rendering Showcase
09 The Daily Dweebs - 8K UHD Stereoscopic 3D
17 Big Buck Bunny
18 Elephants Dream
```

範囲は `開始:終了:間隔` の形で書き、どれも省ける。

| 書き方 | 選ばれる動画 |
|---|---|
| `5` | 5 番目 |
| `1:3` | 1 番目から 3 番目まで |
| `10:` | 10 番目から最後まで |
| `:5` | 最初から 5 番目まで |
| `-2:` | 最後の 2 本 |
| `::2` | 1 本おき（1、3、5…） |
| `::-1` | 最後から逆順にすべて |

終了の番号は範囲に含まれる。Python のスライスに似ているが、この点が違う。負の番号は最後から数える。

間隔に負の数を書くと、逆の順番で処理される。

```console
$ yt-dlp --flat-playlist -I ::-6 --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
18 Elephants Dream
12 Glass Half - Blender animated cartoon
06 Sprite Fright - Blender Open Movie
```

## 番号を付けて保存する

`-I` で一部を選んでも、`playlist_index` は再生リストの中でのもとの番号のままになる。出力テンプレートに使えば、あとから残りを取得しても番号がずれない。

```console
$ yt-dlp -f 18 -I 11,14 -o '%(playlist)s/%(playlist_index)s - %(title)s.%(ext)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Downloading webpage
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Redownloading playlist API JSON with unavailable videos
[download] Downloading playlist: Blender Open Movies
[youtube:tab] Playlist Blender Open Movies: Downloading 2 items of 18
[download] Downloading item 1 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
[download] 100% of    6.41MiB in 00:00:00 at 31.46MiB/s
[download] Downloading item 2 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=Z4C82eyhwgU
...
[info] Z4C82eyhwgU: Downloading 1 format(s): 18
[download] Destination: Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
[download] 100% of    8.41MiB in 00:00:03 at 2.74MiB/s
[download] Finished downloading playlist: Blender Open Movies
```

`%(playlist_index)s` は 0 で埋められて桁がそろう。**桁数は再生リストの本数ではなく、そのとき選んだなかでいちばん大きい番号で決まる。**

```console
$ yt-dlp --flat-playlist -I 1:2 --print '%(playlist_index)s | %(playlist_index)03d | %(playlist_autonumber)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 | 001 | 1
2 | 002 | 2
```

`-I 1:2` で取ると `1` と `2` になり、あとから `-I 3:18` で残りを取ると `03` から `18` になる。同じディレクトリに一桁と二桁の番号が混ざるので、ファイル名の順に並べても再生リストの順にならない。分けて取得するつもりなら、`%(playlist_index)03d` のように桁数を自分で決めておく。

上の実行例の二つめの列がその書き方である。三つめの `playlist_autonumber` は選んだなかでの通し番号を表す。`-I 11,14` で取ったときは、`playlist_index` が `11` と `14`、`playlist_autonumber` が `1` と `2` になる。

## 新しい順の再生リスト

チャンネルの「動画」タブのように、新しい動画が先頭に来る一覧がある。こうした一覧では、番号は動画が増えるたびにずれる。`-I :10` は「最新の 10 本」という意味になり、実行するたびに違う動画を指す。

番号を名前に使うと、あとから取得した動画と番号が重なる。新しい順の一覧では、番号の代わりに投稿日を名前に入れるのがよい（`-o '%(upload_date)s %(title)s.%(ext)s'`）。

## そのほかの順番と打ち切り

| オプション | 動き |
|---|---|
| `--playlist-random` | ランダムな順番でダウンロードする |
| `--max-downloads 数` | 指定した本数をダウンロードしたら終える |
| `--skip-playlist-after-errors 数` | エラーが指定した回数に達したら、その再生リストの残りを飛ばす |
| `--lazy-playlist` | 一覧をすべて読み終える前に、読めた動画から順に処理する |

`--max-downloads` で打ち切ったときの終了コードは 101 になる。エラーの 1 と区別できるので、スクリプトから呼ぶときの判定に使える。

`--lazy-playlist` は、数千本ある一覧の先頭だけが欲しいときに役立つ。ただし、全体の本数が分からないまま進むので、本数を表す `n_entries` のフィールドと `--playlist-random` は使えない。
