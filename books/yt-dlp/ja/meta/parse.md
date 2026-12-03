# `--parse-metadata` / `--replace-in-metadata`: メタデータを書き換える

動画サイトの情報は、手元で使いたい形になっているとは限らない。題名に「- Blender Open Movie」のような決まり文句が付いている。シリーズ名と話数が題名の中に埋まっている。アーティストの欄には投稿者の名前ではなく別の値を入れたい。yt-dlp は、抽出した情報を、ファイル名やタグに使う前に書き換えられる。

書き換えた結果は、出力テンプレート、`--print`、`--embed-metadata` のどれにも反映される。

## `--replace-in-metadata`: 正規表現で置き換える

`--replace-in-metadata` は、フィールドの値を正規表現で置き換える。引数は三つで、フィールド名、正規表現、置き換える文字列の順に渡す。

```console
$ yt-dlp --replace-in-metadata title ' - Blender Open Movie$' '' --print title --print filename 'https://www.youtube.com/watch?v=_cMxraX_5RE'
Sprite Fright
Sprite Fright [_cMxraX_5RE].webm
```

題名の末尾の決まり文句を空文字列に置き換えた。`title` が変わったので、ファイル名も変わっている。

フィールド名は `title,uploader` のように `,` で区切って複数書ける。正規表現は Python の `re` モジュールの書き方で、置き換える文字列では `\1` で括弧の中身を参照できる。

## `--parse-metadata`: 値を読み取って別のフィールドに入れる

`--parse-metadata` は、あるフィールドの値から一部を読み取り、別のフィールドに入れる。引数は `もと:読み取り方` の形で、最初の `:` が区切りになる。

読み取り方には名前付きのグループを含む正規表現を書ける。グループの名前がフィールドの名前になる。

```console
$ yt-dlp --parse-metadata 'title:(?P<series>.+) (?P<episode_number>\d+): (?P<episode>.+)' --print '%(series)s / %(episode_number)s / %(episode)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes / 3 / Llamigos
```

題名の `Caminandes 3: Llamigos` から、シリーズ名、話数、エピソード名の三つを取り出した。

正規表現の代わりに、出力テンプレートに似た形でも書ける。`%(名前)s` のところがその名前のフィールドとして読み取られる。

```console
$ yt-dlp --parse-metadata 'title:%(series)s - %(studio)s Open Movie' --print '%(series)s | %(studio)s' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
Sprite Fright | Blender
```

音楽の動画でよくある「アーティスト - 曲名」の題名なら、`--parse-metadata 'title:%(artist)s - %(track)s'` で二つに分けられる。

**題名が読み取り方に合わなければ、フィールドは作られず、エラーにもならない。** 次の例の題名には区切りの「 - 」がないので、何も読み取られない。

```console
$ yt-dlp --parse-metadata 'title:(?P<artist>.+) - (?P<track>.+)' --print '%(artist)s | %(track)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
NA | NA
```

題名の形がそろっていない再生リストでは、合わなかった動画に `NA` の名前が付く。出力テンプレートの側で `%(artist|Unknown)s` のように、値がないときの文字列を決めておくとよい。

## もとの側にテンプレートを書く

`:` の左にはフィールド名の代わりに出力テンプレートを書ける。フィールドを組み合わせたり、書式を整えたりした結果を、別のフィールドに入れられる。

```console
$ yt-dlp --parse-metadata '%(upload_date>%Y)s:%(meta_date)s' --print meta_date 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
2016
```

投稿日から年だけを取り出して、`meta_date` というフィールドに入れた。

## `meta_`: 埋め込むタグを直接決める

`--embed-metadata` が書き込むタグは `meta_` で始まるフィールドで上書きできる。`meta_artist` に値を入れると、それが `artist` のタグになる。

```console
$ yt-dlp --parse-metadata 'uploader:%(meta_artist)s' --embed-metadata URL
$ yt-dlp --parse-metadata ':(?P<meta_synopsis>)' --embed-metadata URL
```

一つめは `artist` のタグに投稿者の名前を入れる。二つめは `synopsis` のタグを空にして、説明文が二重に入らないようにする。もとの側を空にすると、空文字列を読み取ることになる。

上の `meta_date` の例は日付のタグを `20160130` のような八桁の値ではなく、年だけにするためのものだった。

## 書き換えの順番と時点

`--parse-metadata` と `--replace-in-metadata` はコマンドラインに書いた順に実行される。置き換えた結果を読み取ることも、読み取った結果を置き換えることもできる。

どちらも既定では抽出の直後に実行される。形式の選択より前なので、`ext` や `format_id` のような、形式が決まってから付くフィールドはまだない。実行する時点は引数の先頭に `時点:` を付けて変えられる。時点の名前は[「情報を取り出す」](../print/README.md)で説明する。

## 説明文にある別の動画も取得する

`additional_urls` というフィールドに URL を入れると、yt-dlp はその URL も続けてダウンロードする。

```console
$ yt-dlp --parse-metadata 'description:(?P<additional_urls>https?://www\.vimeo\.com/\d+)' URL
```

説明文の中に最初に出てくる Vimeo の URL を、追加の対象にしている。
