# `--match-filters` / `--dateafter`: 条件に合う動画だけを取る

番号ではなく中身で選びたいことがある。短い動画だけ、今年に入ってからの動画だけ、ライブ配信の録画は除く、といった選び方である。こうした条件は動画の情報を見ないと判定できない。yt-dlp は動画を一本ずつ抽出し、条件に合わないものを飛ばす。

## `--dateafter` / `--datebefore`: 投稿日で絞る

`--dateafter` は、その日以降に投稿された動画だけを取る。次の例は再生リストの先頭の 4 本のうち、2025 年以降のものを選ぶ。`-s` を付けているので、ダウンロードはしない。

```console
$ yt-dlp -s -I 1:4 --dateafter 20250101 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 4 items of 18
[download] Downloading item 1 of 4
...
[info] 39h7ZJbRcsw: Downloading 1 format(s): 401+251-15
[download] Downloading item 2 of 4
...
[info] l5OZu-IrXpw: Downloading 1 format(s): 701+251
[download] Downloading item 3 of 4
...
[download] 2024-11-07 upload date is not in range 2025-01-01 to 9999-12-31
[download] Downloading item 4 of 4
...
[download] 2023-09-12 upload date is not in range 2025-01-01 to 9999-12-31
[download] Finished downloading playlist: Blender Open Movies
```

3 本目と 4 本目は、投稿日が範囲の外にあるので飛ばされた。飛ばされた動画についても、`...` で省いた部分で抽出が行われている。投稿日は動画のページを読まないと分からないからである。

日付は `YYYYMMDD` のほかに、今日からの相対的な書き方ができる。

| 書き方 | 意味 |
|---|---|
| `20250101` | 2025 年 1 月 1 日 |
| `today` | 今日 |
| `yesterday` | 昨日 |
| `today-2weeks` | 2 週間前 |
| `now-6months` | 6 か月前 |

単位は `day`、`week`、`month`、`year` である。`--datebefore` はその日以前、`--date` はその日ちょうどの動画を選ぶ。日付は UTC で比べられる。

## `--match-filters`: フィールドの値で絞る

`--match-filters` には出力テンプレートで使えるフィールドと、形式のフィルターと同じ演算子で条件を書く。

```console
$ yt-dlp --flat-playlist --match-filters 'duration<180' --print '%(playlist_index)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
01 1:22 OVERGROWN - Blender Feature Film (Teaser)
09 1:01 The Daily Dweebs - 8K UHD Stereoscopic 3D
11 2:31 Caminandes 3: Llamigos
14 2:27 "Caminandes 2: Gran Dillama" - Blender Animated Short
```

長さが 180 秒より短い動画だけが残った。条件の書き方は次のとおりである。

| 書き方 | 意味 |
|---|---|
| `duration<180` | 数値を比べる。`<`、`<=`、`>`、`>=`、`=`、`!=` |
| `title*=Blender` | 文字列を比べる。`=`、`^=`、`$=`、`*=`、`~=`（正規表現） |
| `is_live` | フィールドがあって真である |
| `!is_live` | フィールドがないか、偽である |
| `duration<180 & view_count>1000` | `&` でつなぐと、両方を満たすもの |
| `like_count>?100` | `?` を付けると、値が分からない動画も残す |

`--match-filters` を複数回書くと、どれか一つを満たす動画が残る。「かつ」は一つの値の中で `&` を使い、「または」はオプションを重ねる、と覚えておけばよい。

よく使う条件を挙げる。

```console
$ yt-dlp --match-filters '!is_live & live_status!=is_upcoming' URL
$ yt-dlp --match-filters 'duration>60' URL
$ yt-dlp --match-filters "title~='(?i)tutorial'" URL
```

一つめは配信中と配信予定のものを除く。二つめは 60 秒以下の動画（多くはショート動画）を除く。三つめは題名に `tutorial` を含むものを、大文字と小文字を区別せずに選ぶ。

**`--match-filters` の中では、`today-2weeks` のような相対的な日付は使えない。** `upload_date>=today-1month` と書くと、エラーにはならず、すべての動画が条件に合わないと判定される。相対的な日付が使えるのは `--dateafter` などの日付専用のオプションだけで、`--match-filters` では `upload_date>=20260101` のように八桁の数で書く。

## 一覧にある情報と、抽出しないと分からない情報

上の `duration<180` の例は `--flat-playlist` を付けたまま働いた。YouTube の再生リストの一覧には、題名、長さ、再生数が含まれているからである。一方、投稿日は一覧に含まれない。

```console
$ yt-dlp --flat-playlist --print '%(playlist_index)s %(upload_date)s %(view_count)s %(url)s' -I 1:2 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 NA 438000 https://www.youtube.com/watch?v=39h7ZJbRcsw
2 NA 625000 https://www.youtube.com/watch?v=l5OZu-IrXpw
```

`--flat-playlist` を付けないふつうのダウンロードでも、yt-dlp は一覧の情報だけで条件を判定できるときは、抽出の前に動画を飛ばす。長さや題名での絞り込みは、大きな再生リストでも速い。投稿日での絞り込みは、一本ずつの抽出が必要になるので遅い。

## `--break-match-filters`: 合わない動画が出たところで止める

新しい順に並んだ一覧で「今年の動画だけ」を取るとき、今年でない動画が一本出たら、その先はすべて古い動画である。残りを一本ずつ抽出して確かめるのは無駄になる。`--break-match-filters` は、条件に合わない動画が出た時点で全体を打ち切る。

```console
$ yt-dlp -I 1:6 --break-match-filters 'upload_date>=20240101' --print '%(upload_date)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
20260914 OVERGROWN - Blender Feature Film (Teaser)
20260511 SINGULARITY - Painterly Space Adventure
20241107 Project Gold - Blender Stylized Rendering Showcase
```

`-I 1:6` で 6 本を対象にしたが、4 本目（2023 年）が条件に合わなかったので、そこで終わった。5 本目と 6 本目は抽出されていない。打ち切ったときの終了コードは 101 になる。

**`--dateafter` には、この打ち切りの働きがない。** 範囲の外の動画を飛ばすだけで、一覧の最後まで抽出を続ける。新しい順の一覧を日付で区切るなら、`--break-match-filters 'upload_date>=日付'` と書くほうが速い。古い順に並んだ一覧では先頭の古い動画で止まってしまうので、使えない。

複数の URL を渡したとき、打ち切りは残りの URL にも及ぶ。URL ごとに打ち切って次の URL へ進ませるには、`--break-per-input` を付ける。このときは、打ち切っても終了コードが 0 になる。
