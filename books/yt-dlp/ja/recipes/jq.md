# `jq` で再生リストを集計する

再生リストを全部見るのに何時間かかるのか。いちばん短い動画はどれか。ダウンロードする前に、こうしたことを知りたいときがある。yt-dlp は情報を JSON で出力できるので、JSON を加工するコマンドの `jq` に渡せば、集計や並べ替えが一行で書ける。

`--flat-playlist` を付ければ、動画を一本ずつ抽出しないので、数百本の再生リストでも数秒で終わる。

## 合計の長さを求める

```console
$ yt-dlp -J --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq '[.entries[].duration] | add / 60 | floor'
115
```

18 本を合わせて 115 分である。

- `-J` は、再生リストの全体を一つの JSON にする。動画の一覧は `entries` に入る。
- `[.entries[].duration]` は、動画ごとの長さ（秒）を取り出して、配列にする。
- `add / 60 | floor` は、合計して分に直し、端数を切り捨てる。

非公開や削除済みの動画が混ざっていると、その動画の `duration` は `null` になる。`jq` の `add` は `null` を 0 として扱うので、合計は取れる動画の分だけになる。

## 短い順に並べる

```console
$ yt-dlp -J --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq -r '.entries | sort_by(.duration) | .[:3][] | "\(.duration)\t\(.title)"'
61	The Daily Dweebs - 8K UHD Stereoscopic 3D
82	OVERGROWN - Blender Feature Film (Teaser)
147	"Caminandes 2: Gran Dillama" - Blender Animated Short
```

`sort_by(.duration)` で長さの順に並べ、`.[:3]` で先頭の三つを取り、長さと題名をタブで区切って表示している。`-r` は、結果を JSON の文字列としてではなく、そのままの文字として出力させる。

`"\(.url)"` を出力すれば、動画の URL の一覧になる。それを `yt-dlp -a -` に渡せば、`jq` で選んだ動画だけをダウンロードできる。

```console
$ yt-dlp -J --flat-playlist URL | jq -r '.entries | sort_by(.duration) | .[:3][] | .url' | yt-dlp -a -
```

`--match-filters` では書けない「短いほうから三本」のような選び方が、これでできる。

## 一本ずつ流して処理する

`-J` は、全体が一つの JSON になるまで何も出力しない。`-j` は、動画ごとに一行の JSON を出力するので、`jq` が一行ずつ処理できる。

```console
$ yt-dlp -j --flat-playlist URL | jq -r 'select(.duration < 180) | .title'
```

`jq` に配列ではなく一つずつのオブジェクトが渡るので、`.entries[]` は要らない。`sort_by` のように全体が要る処理には `-J`、選別や変換には `-j` が向いている。

## 形式を調べる

`--flat-playlist` を付けない `-j` の出力には、形式の一覧が `formats` として入る。`-F` の表に出ない値もここから取り出せる。

```console
$ yt-dlp -j 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | jq -r '.formats[] | select(.height == 720 and .protocol == "https") | "\(.format_id) \(.vcodec) \(.filesize)"'
136 avc1.4D401F 11586906
247 vp9 16833637
398 av01.0.05M.08 13425618
```

720p の三つの形式の、コーデックと正確なバイト数である。同じ解像度でも、H.264、VP9、AV1 でサイズが違うことが分かる。

## `jq` を使わない方法

出力が単純なら、`--print` のテンプレートだけで足りることも多い。

```console
$ yt-dlp --flat-playlist --print '%(duration)s %(title)s' URL | sort -n | head -3
```

`jq` が要るのは、合計や平均のような集計と、JSON の深いところにある値を条件に使うときである。

**`-j` や `-J` の出力を保存したり人に渡したりするときは、`formats` の中の URL に注意する。** YouTube の URL には、取得したときの IP アドレスが含まれる。`--flat-playlist` を付けた出力には `formats` がないので、この心配はない。
