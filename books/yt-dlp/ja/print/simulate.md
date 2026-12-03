# `-s` / `--skip-download`: ダウンロードせずに確かめる

数 GB の動画や数百本の再生リストに新しいオプションを試すとき、結果が分かるまで待つのはつらい。形式の指定が合っているか、フィルターで何本残るか、ファイル名がどうなるか。これらはダウンロードの前の段階で決まっている。yt-dlp には、ダウンロードを省いて途中まで実行するオプションが二つある。止まる位置が違うので、確かめたいことに合わせて選ぶ。

| オプション | 抽出 | 形式の選択 | ファイルの書き出し | 動画のダウンロード |
|---|---|---|---|---|
| なし | する | する | する | する |
| `--skip-download` | する | する | する | しない |
| `-s`、`--simulate` | する | する | しない | しない |

## `-s`: 何も書かずに確かめる

`-s`（`--simulate`）は、抽出と形式の選択までを行い、ディスクには何も書かない。

```console
$ yt-dlp -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:deno] Solving JS challenges using deno
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

最後の行に `Downloading 1 format(s)` とあるが、ダウンロードは行われていない。この行は、どの形式が選ばれたかを知らせているだけである。

`-s` で確かめられるのは次のことである。

- URL が対応しているか。対応していなければ、ここでエラーになる。
- どの形式が選ばれるか。`-f` や `-S` の指定が思ったとおりかが分かる。
- 再生リストのどの動画がフィルターを通るか。

`-F`、`--print`、`-j`、`--list-subs`、`--list-thumbnails` は、付けるだけで `-s` と同じ状態になる。これらを付けたうえでダウンロードもしたいときは、`--no-simulate` を付ける。

## `--skip-download`: 動画以外を書き出す

`--skip-download` は、動画のダウンロードだけを省く。字幕、サムネイル、info.json などのファイルは書き出される。

```console
$ yt-dlp --skip-download --write-subs --sub-langs ja 'https://www.youtube.com/watch?v=eRsGyueVLvQ'
```

すでに持っている動画に、字幕だけをあとから足す、という場面で使える。動画と同じ出力テンプレートで実行すれば、字幕のファイルは動画と同じ名前になる。

## 形式が実際に取れるかを確かめる

`-s` が確かめるのは、形式が一覧に載っているかどうかまでである。一覧に載っていても、ダウンロードしようとすると拒まれる形式がある。`--check-formats` を付けると、yt-dlp は選ぼうとした形式に実際にアクセスして、取得できるものだけを候補にする。そのぶん、形式の選択に時間がかかる。

## 失敗を見分ける

スクリプトから呼ぶときは、終了コードで結果を見分ける。

| 終了コード | 意味 |
|---|---|
| 0 | すべて成功した |
| 1 | エラーがあった。再生リストの一部の動画だけが失敗したときも 1 になる |
| 2 | オプションの書き方が誤っている |
| 100 | 更新のために再起動が必要 |
| 101 | `--max-downloads`、`--break-on-existing`、`--break-match-filters` で打ち切った |

再生リストの途中でエラーがあっても、yt-dlp は残りを続けてから 1 で終わる。どの動画が失敗したかは終了コードからは分からないので、`--download-archive` と組み合わせて、もう一度実行すれば失敗した分だけが試されるようにしておくとよい（[「`--download-archive`: 新しい動画だけを取る」](../playlist/archive.md)）。

`-i`（`--ignore-errors`）を付けると、後処理のエラーも無視して続ける。後処理に失敗しても、ダウンロードは成功したものとして扱われる。

警告を消すには `--no-warnings`、ログを消すには `-q`（`--quiet`）を付ける。`-q` を付けてもエラーは標準エラー出力に出る。
