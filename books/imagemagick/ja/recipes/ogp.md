# 文字入りの OGP 画像を作る

記事のリンクを SNS に貼ると、記事のタイトルを載せた画像が表示されることがある。この画像（OGP 画像）を、記事ごとに手で作るのは続かない。タイトルを受け取って画像を作るスクリプトにしておけば、記事を足すたびに 1 行で済む。大きさはよく使われる 1200×630 にする。

## 文字は、そのまま渡さない

`caption:` や `label:` に渡した文字は 2 つの決まりで読み換えられる。`@` で始まる文字列はファイルの名前として読まれて、ファイルの中身が描かれる。`%` から始まる記号は画像の情報に置き換えられる（[「`-annotate` / `label:` / `caption:`: 文字を描く」](../draw/text.md)）。タイトルが外から入ってくるなら、どちらも見過ごせない。

```console
$ printf 'file-content\n' > secret.txt
$ magick -size 500x -font IPAPGothic -pointsize 32 caption:'@secret.txt' unsafe-at.png
$ magick -size 500x -font IPAPGothic -pointsize 32 caption:'w=%w' unsafe-percent.png
$ magick -define ogp:title='@secret.txt' -size 500x -font IPAPGothic -pointsize 32 caption:'%[ogp:title]' safe.png
$ magick unsafe-at.png unsafe-percent.png safe.png -background white -append titles.png
```

![上から、「@secret.txt」と渡したのにファイルの中身の file-content が描かれた画像、「w=%w」と渡したのに「w=500」と描かれた画像、-define 経由で「@secret.txt」がそのまま描かれた画像](../images/ogp-titles.png)

文字は `-define 名前=文字` で設定として渡し、`caption:'%[名前]'` で取り出すと、そのまま描かれる。名前の `ogp:` は自分で付けた接頭辞である。`-define` は、使う `caption:` より前に書く。

サーバーで動かすなら、`policy.xml` の `path` の規則 `@*` でも、`@` からのファイルの読み込みを止められる（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。この規則があると、`caption:'@secret.txt'` のような書き方は、エラーで止まる。`-define` を経由した書き方は、規則があっても、文字をそのまま描いた。

## 画像を組み立てる

画像は次の部品でできている。

- 1200×630 の薄い黄色の背景と、下の幅 90 ピクセルの濃い黄色の帯。
- 帯の左に、サイトの名前。右に、ロゴ。
- 背景の中央に、タイトル。長いタイトルは折り返して、枠に収まるように縮める。

`caption:` は、高さを省いて `-size 1000x` と書くと、文字の高さぎりぎりの画像を作る。このとき、フォントによっては、英字の下に出る部分（`g` や `p`）が欠ける。

```console
$ magick -size 1000x -background none -font IPAPGothic -pointsize 72 caption:'Image gpq' -trim +repage -format '高さを省く: %wx%h\n' info:
高さを省く: 340x63
$ magick -size 1000x600 -background none -font IPAPGothic -pointsize 72 caption:'Image gpq' -trim +repage -format '高さを 600 にする: %wx%h\n' info:
高さを 600 にする: 340x67
```

高さを省くと、同じ文字が 4 ピクセル低い画像になった。欠けた分である。そこで、高さを十分に大きくして書き、あとから `-trim +repage` で、周りの透明な部分を切り落とす。切り落としたあとに、`-resize '1000x340>'` で、枠より大きいときだけ縮める。

```console
$ cat > ogp.sh <<'EOF'
#!/bin/sh
# 使い方: ogp.sh タイトル 出力ファイル（カレントディレクトリの logo.png を使う）
magick -define ogp:title="$1" \
  -size 1200x630 xc:'#fffaf0' \
  -fill '#ffd23f' -draw 'rectangle 0,540 1199,629' \
  \( -size 1000x600 -background none -fill '#3b3b3b' -font IPAPGothic -pointsize 72 \
     caption:'%[ogp:title]' -trim +repage -resize '1000x340>' \) \
  -gravity west -geometry +100-45 -composite \
  \( logo.png -resize 72x72 \) -gravity southeast -geometry +100+9 -composite \
  -font DejaVu-Sans-Bold -pointsize 32 -fill '#3b3b3b' -gravity southwest \
  -annotate +100+27 'handbooks.example.com' \
  "$2"
EOF
```

タイトルを置く `-geometry +100-45` は `-gravity west` で、左端から 100 ピクセル、縦は画像の中央から 45 ピクセル上である。黄色の帯が下の 90 ピクセルを使うので、帯の分の半分だけ上にずらして、帯より上の領域の中央に合わせている。帯の中の `+100+9` と `+100+27` は、`southeast` と `southwest` の基準が下の辺なので、下の辺からの距離である。

## 作る

短いタイトルと、折り返しの要る長いタイトルで、画像を作る。

```console
$ sh ogp.sh 'ImageMagick の使い方' ogp-short.png
$ sh ogp.sh 'ブログ用の写真を整えて、サムネイルを一括で作り、スクリーンショットに影を付けて、OGP 画像まで 1 本のスクリプトにまとめる' ogp-long.png
$ sh ogp.sh '@secret.txt 50% %w' ogp-tricky.png
$ magick identify -format '%f: %wx%h、%b\n' ogp-short.png ogp-long.png ogp-tricky.png
ogp-short.png: 1200x630、69139B
ogp-long.png: 1200x630、203180B
ogp-tricky.png: 1200x630、66774B
$ magick ogp-short.png -resize 50% ogp-short-small.png
$ magick ogp-long.png -resize 50% ogp-long-small.png
```

![薄い黄色の背景の中央に「ImageMagick の使い方」と 1 行で書かれ、下の濃い黄色の帯に、サイトの名前と、青いロゴがある](../images/ogp-short.png)

![長いタイトルが 4 行に折り返されて、枠に収まっている。下の帯は同じである](../images/ogp-long.png)

短いタイトルは、72 ポイントで 1 行に、長いタイトルは、4 行に折り返されて、枠に収まるように縮められた。3 つ目の `@secret.txt 50% %w` もそのままの文字で描かれる。

フォントの `IPAPGothic` はこの環境で使えるものである。手元では `magick -list font` で使えるフォントの名前を確かめて、置き換える。
