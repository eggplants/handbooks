# フィルター

動画を半分の大きさにしたい。隅にロゴを入れたい。倍速にしたい。どれも、展開したフレームに手を加える処理で、`ffmpeg` ではフィルターが受け持つ。フィルターは数百種類あるが、書き方の規則は共通している。規則を一度覚えれば、初めて使うフィルターも `ffmpeg -h filter=名前` を見て書けるようになる。

## 一つのフィルターの書き方

フィルターは名前に続けて `=` とオプションを書く。オプションは `名前=値` の形で、`:` で区切る。

```text
scale=w=640:h=360
```

よく使うオプションは名前を省いて順番だけで書ける。`scale` なら 1 番めが幅、2 番めが高さなので、`scale=640:360` と書いても同じ意味になる。

## つなぎ方は二通りある

![-vf は一本のストリームにフィルターを順に通す。-filter_complex は複数の入力をラベルで受け取り、一つにまとめられる](../images/filtergraph.svg)

一本の映像に、フィルターを順番にかけるだけなら `-vf` を使う。フィルターを `,` でつなぐと、左から順に通る。音声には `-af` を使う。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=640:-2,fps=15" -af "volume=0.5" small.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of default=nw=1 small.mp4
width=640
height=360
r_frame_rate=15/1
```

映像を二本受け取って一本にする、一本を二本に分ける、といった枝分かれのある処理は `-vf` では書けない。`-filter_complex` を使い、フィルターの入力と出力に `[名前]` の形のラベルを付けてつなぐ。こちらは[「`-filter_complex`: 複数の入力と出力をつなぐ」](complex.md)で説明する。

フィルターをつないだもの全体を、フィルターグラフと呼ぶ。

## 引用符で囲む

フィルターグラフには `,`、`;`、`[`、`(` のような、シェルが特別に扱う文字がよく出てくる。全体を引用符で囲んでおけば、シェルに解釈されずに `ffmpeg` へ渡る。本書の例は単純なものを除いて `"` で囲んでいる。

フィルターのオプションの値に `,` や `:` を含めたいときは、`ffmpeg` の側の区切りと区別するために、`\` を前に置くか、値を `'` で囲む。式の中の `,` がよくある例である。

```console
$ ffmpeg -v error -i input.mp4 -vf "hflip=enable='between(t,2,5)'" -c:a copy flip.mp4
```

`hflip` は左右を反転するフィルターで、`enable` に式を渡すと、式が真のあいだだけ働く。`between(t,2,5)` は、時刻 `t` が 2 秒から 5 秒のあいだ真になる。式の中の `,` がフィルターの区切りと読まれないよう、式を `'` で囲んだ。`enable` は多くのフィルターが共通して持つオプションで、使えるかどうかは `ffmpeg -h filter=名前` の最後の行で分かる。

## フィルターとストリームコピーは両立しない

フィルターは展開したフレームに働くので、フィルターをかけるストリームは必ず再エンコードされる。`-c copy` と一緒に書くと、エラーで止まる。

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=640:-2" -c copy bad.mp4
[vost#0:0/copy @ 0x638d173bfdc0] Filtergraph 'scale=640:-2' was specified, but codec copy was selected. Filtering and streamcopy cannot be used together.
Error opening output file bad.mp4.
Error opening output files: Invalid argument
```

映像にフィルターをかけるなら `-c:a copy` だけを、音声にかけるなら `-c:v copy` だけを書く。フィルターをかけない側は、コピーで済ませられる。
