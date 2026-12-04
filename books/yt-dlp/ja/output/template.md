# `-o`: 出力テンプレートでファイル名を決める

出力テンプレートは、ふつうの文字と、`%(名前)s` の形のフィールドでできている。フィールドは抽出で得た動画の情報に置き換わる。

```console
$ yt-dlp --print filename -o '%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos.webm
```

`%` は多くのシェルで特別な意味を持たないが、`(` と `)` は持つので、テンプレートは引用符で囲む。Windows のバッチファイルの中では、`%` を `%%` と二つ重ねて書く。

## よく使うフィールド

| フィールド | 内容 | 例 |
|---|---|---|
| `id` | 動画の ID | `SkVqJ1SGeL0` |
| `title` | 題名 | `Caminandes 3: Llamigos` |
| `ext` | 拡張子 | `webm` |
| `uploader` | 投稿者の名前 | `Blender` |
| `channel` | チャンネルの名前 | `Blender` |
| `upload_date` | 投稿日（UTC、`YYYYMMDD`） | `20160130` |
| `duration` | 長さ（秒） | `150` |
| `duration_string` | 長さ | `2:30` |
| `height`、`width`、`fps` | 選ばれた形式の高さ、幅、フレームレート | `1080`、`1920`、`24` |
| `playlist` | 再生リストの名前 | `Blender Open Movies` |
| `playlist_index` | 再生リストの中での番号 | `11` |
| `extractor` | extractor の名前 | `youtube` |

フィールドの一覧は[「出力テンプレートのフィールド」](../appendix/fields.md)にまとめた。どのフィールドが使えるかはサイトと動画によって違う。その動画で使えるフィールドは、`-j` の出力で確かめられる（[「`-j` / `-J` / `--write-info-json`: JSON で受け取る」](../print/json.md)）。

**`.%(ext)s` は必ずテンプレートの最後に置く。** `-o video.mp4` のように拡張子を書き込むと、実際の形式が `webm` でも名前だけが `mp4` になり、後処理が失敗することがある。

## 値がないフィールド

動画が持っていないフィールドは `NA` に置き換わる。

```console
$ yt-dlp --print filename -o '%(artist)s - %(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
NA - Caminandes 3： Llamigos.webm
```

フィールド名のあとに `|` と文字列を書くと、値がないときにその文字列が使われる。

```console
$ yt-dlp --print filename -o '%(artist|Unknown)s - %(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Unknown - Caminandes 3： Llamigos.webm
```

`NA` の代わりに使う文字列を全体で変えるには、`--output-na-placeholder` を使う。

## フィールドの書式

`%(名前)s` の `s` は Python の `%` 書式の型である。数値のフィールドには `d` や桁数の指定が使える。`%(playlist_index)03d` は三桁になるよう 0 で埋め、`%(title).10s` は先頭の 10 文字だけを使う。

かっこの中には名前に続けて次の指定を書ける。

| 書き方 | 意味 | 例 |
|---|---|---|
| `名前.キー` | リストや辞書の中の値を取り出す | `%(tags.0)s` |
| `名前.開始:終了` | 文字列やリストの一部を取り出す | `%(id.0:4)s` |
| `名前+数`、`名前-数` | 数値に足す、引く | `%(playlist_index+100)d` |
| `名前>書式` | 日付や時間を `strftime` の書式で整える | `%(upload_date>%Y-%m-%d)s` |
| `名前1,名前2` | 最初に値のあるフィールドを使う | `%(release_date,upload_date)s` |
| `名前&文字列` | 値があるときに、その文字列に置き換える | <code>%(playlist_index&amp;{} - &#124;)s</code> |
| <code>名前&#124;文字列</code> | 値がないときに、その文字列を使う | <code>%(uploader&#124;Unknown)s</code> |

いくつかを組み合わせた例を挙げる。

```console
$ yt-dlp --print filename -o '%(title).10s (%(duration>%M-%S)s).%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes (02-30).webm
$ yt-dlp --print filename -o '%(height)dp%(fps)d %(id.0:4)s %(tags.0)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
1080p24 SkVq blender.webm
$ yt-dlp --print filename -o '%(release_year,upload_date>%Y|Unknown)s/%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
2016/Caminandes 3： Llamigos.webm
```

三つめは、公開年（`release_year`）があればそれを、なければ投稿日の年を使い、どちらもなければ `Unknown` にする。

`&` は、値があるときだけ区切りの文字を付けたい、という場面で使う。次のテンプレートは、再生リストの中の動画には `11 - 題名` のように番号を付け、単独の動画には何も付けない。`{}` の位置に値が入る。

```console
$ yt-dlp --print filename -o '%(playlist_index&{} - |)s%(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos.webm
```

## 型の追加

`s` や `d` のほかに、yt-dlp が足した型がある。

| 型 | 意味 |
|---|---|
| `B` | バイト列として扱う。`%(title).200B` は、文字の途中で切らずに 200 バイト以内に収める |
| `j` | JSON にする。`#j` で改行と字下げを入れる |
| `l` | リストをカンマと空白でつなぐ。`#l` で改行でつなぐ |
| `q` | シェルで安全に使えるよう引用符で囲む |
| `D` | `10M` のように、桁を表す接尾辞を付ける |
| `S` | ファイル名に使えるよう文字を置き換える。`#S` で ASCII に制限する |
| `U` | Unicode の正規化（NFC）を行う |

`B` は、ファイル名が長すぎるというエラーへの対処に使える。ファイルシステムの上限は文字数ではなくバイト数で決まるので、日本語の題名は `.100s` より `.200B` のほうが確実に収まる。

## ディレクトリを作る

テンプレートに `/` を含めると、そこがディレクトリの区切りになる。ないディレクトリは作られる。

```console
$ yt-dlp -f 18 -I 11,14 -o '%(playlist)s/%(playlist_index)s - %(title)s.%(ext)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] Destination: Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
...
[download] Destination: Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
...
$ find . -type f | sort
./Blender Open Movies/11 - Caminandes 3： Llamigos.mp4
./Blender Open Movies/14 - ＂Caminandes 2： Gran Dillama＂ - Blender Animated Short.mp4
```

フィールドの値に含まれる `/` はディレクトリの区切りにはならず、別の文字に置き換えられる。区切りになるのは、テンプレートに直接書いた `/` だけである。

## ファイルの種類ごとのテンプレート

字幕やサムネイルなど、動画と一緒に書き出すファイルには、種類ごとに別のテンプレートを指定できる。`-o` の値の先頭に、種類の名前と `:` を付ける。

```console
$ yt-dlp -q -f 18 --write-thumbnail -o '%(title)s.%(ext)s' -o 'thumbnail:thumbs/%(id)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ find . -type f
./Caminandes 3： Llamigos.mp4
./thumbs/SkVqJ1SGeL0.webp
```

種類の名前は `subtitle`、`thumbnail`、`description`、`infojson`、`link`、`pl_thumbnail`、`pl_description`、`pl_infojson`、`chapter`、`pl_video` である。`pl_` で始まるものは再生リストそのものの情報を書き出すファイルにあたる。種類のテンプレートを空にすると（`-o "thumbnail:"`）、その種類のファイルは書き出されない。

## 実際の名前を知る

後処理で拡張子が変わると、テンプレートから予想した名前と、できあがったファイルの名前が食い違う。`--print filename` が表示するのは後処理の前の名前である。できあがったファイルのパスは `--print after_move:filepath` で得られる。

```console
$ yt-dlp -x --print after_move:filepath 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
```

スクリプトからファイルの場所を知りたいときは、名前を予想して組み立てるのではなく、この方法を使う。
