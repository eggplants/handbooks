# よく使うオプションの一覧

本書で扱ったオプションを、書く位置ごとにまとめた。位置の規則は[「コマンドラインの組み立て」](../cli/README.md)で説明している。

## グローバルオプション

コマンド全体にかかる。先頭に書く。

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-y` | 出力を尋ねずに上書きする | [「`ffmpeg -i`: 形式を変換する」](../basics/convert.md) |
| `-n` | 出力がすでにあれば、上書きせずに終了する | 同上 |
| `-v`、`-loglevel` | 表示するログの量 | [「`-hide_banner` / `-loglevel` / `-stats`: ログと進捗を読む」](../basics/log.md) |
| `-hide_banner` | バージョンとビルドの設定を表示しない | 同上 |
| `-stats`、`-nostats` | 進捗の行を表示する、しない | 同上 |
| `-progress` | 進捗を、プログラムが読める形で書き出す | 同上 |
| `-report` | ログをファイルに残す | 同上 |
| `-nostdin` | 標準入力を読まない | [「ディレクトリの動画をまとめて変換する」](../recipes/batch.md) |
| `-filter_complex` | 入力や出力が複数あるフィルターグラフ | [「`-filter_complex`: 複数の入力と出力をつなぐ」](../filters/complex.md) |

## 入力のオプション

`-i` の前に書き、直後の入力にかかる。

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-i` | 入力のファイル、または URL | [「`ffmpeg -i`: 形式を変換する」](../basics/convert.md) |
| `-f` | 入力の形式。`lavfi`、`concat` など | [「`-f lavfi`: テスト用の映像と音声を作る」](../basics/lavfi.md) |
| `-ss` | 読み始める位置 | [「`-ss` / `-t` / `-to`: 範囲を切り出す」](../time/trim.md) |
| `-sseof` | 終わりから数えた、読み始める位置 | 同上 |
| `-t`、`-to` | 読む長さ、読み終える位置 | 同上 |
| `-itsoffset` | 時刻をずらす | [「`-c:s`: 字幕を入れる・取り出す」](../meta/subtitles.md) |
| `-framerate` | 連番の画像を読むときのフレームレート | [「`-framerate` / `-pattern_type`: 連番の画像から動画を作る」](../stills/sequence.md) |
| `-loop 1` | 画像を繰り返し読む | 同上 |
| `-r` | 記録された時刻を無視して、このフレームレートとして読む | [「`-r` / `-fps_mode`: フレームレートを変える」](../video/fps.md) |
| `-safe 0` | concat demuxer で、絶対パスを許す | [「`concat`: 複数のファイルをつなぐ」](../time/concat.md) |
| `-display_rotation` | 回転の情報を上書きする | [「`-metadata` / `-map_metadata` / `-disposition`: タグを書き換える」](../meta/metadata.md) |
| `-hwaccel` | ハードウェアでデコードする | [「ハードウェアエンコーダー」](../video/hardware.md) |

## 出力のオプション

出力のファイル名の前に書き、直後の出力にかかる。

### ストリームの選択とコーデック

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-map` | 出力に入れるストリームを選ぶ | [「`-map`: 出力に入れるストリームを選ぶ」](../cli/map.md) |
| `-vn`、`-an`、`-sn` | 映像、音声、字幕を入れない | 同上 |
| `-c`、`-c:v`、`-c:a`、`-c:s` | エンコーダー、または `copy` | [「`-c copy`: 再エンコードせずに詰め替える」](../basics/copy.md) |
| `-f` | 出力の形式 | [「`ffmpeg -i`: 形式を変換する」](../basics/convert.md) |

### 時間

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-ss` | 書き始める位置。それより前のフレームを捨てる | [「`-ss` / `-t` / `-to`: 範囲を切り出す」](../time/trim.md) |
| `-t`、`-to` | 書く長さ、書き終える位置 | 同上 |
| `-shortest` | いちばん短いストリームが終わったら、出力を終える | [「`-f lavfi`: テスト用の映像と音声を作る」](../basics/lavfi.md) |
| `-frames:v` | 書き出す映像のフレーム数 | [「`-frames:v` / `-update`: 静止画を取り出す」](../stills/extract.md) |

### 映像

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-crf` | 品質。libx264 の既定は 23 | [「`libx264` / `libx265`: `-crf` と `-preset` で品質を決める」](../video/x264.md) |
| `-preset` | 速さと圧縮の釣り合い | 同上 |
| `-tune` | 映像の種類に合わせた調整 | 同上 |
| `-b:v` | 映像のビットレート | [「`-b:v` / `-pass`: ビットレートを指定する」](../video/bitrate.md) |
| `-maxrate`、`-bufsize` | ビットレートの上限と、判定する区間 | 同上 |
| `-pass` | 2 パスエンコードの何回めか | 同上 |
| `-pix_fmt` | ピクセルフォーマット | [「`-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする」](../video/compat.md) |
| `-profile:v`、`-level` | H.264 のプロファイルとレベル | 同上 |
| `-tag:v` | コーデックの識別子 | 同上 |
| `-g` | キーフレームの間隔の上限 | [「キーフレームと `-c copy`: 切り口がずれる理由」](../time/keyframes.md) |
| `-r` | 出力のフレームレート | [「`-r` / `-fps_mode`: フレームレートを変える」](../video/fps.md) |
| `-fps_mode` | フレームの時刻の扱い方 | 同上 |
| `-vf` | 映像のフィルター | [「フィルター」](../filters/README.md) |
| `-s` | 出力の大きさ。`scale` フィルターを使うほうがよい | [「`scale` / `crop` / `pad`: 大きさを変える」](../filters/scale.md) |
| `-q:v` | 品質。JPEG では 2 から 31 | [「`-frames:v` / `-update`: 静止画を取り出す」](../stills/extract.md) |

### 音声

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-b:a` | 音声のビットレート | [「`aac` / `libopus` / `libmp3lame`: コーデックとビットレートを選ぶ」](../audio/codecs.md) |
| `-q:a` | 品質。意味はエンコーダーごとに違う | 同上 |
| `-ar` | サンプリング周波数 | [「`-ar` / `-ac`: サンプリング周波数とチャンネル数を変える」](../audio/resample.md) |
| `-ac` | チャンネル数 | 同上 |
| `-af` | 音声のフィルター | [「`volume` / `loudnorm`: 音量をそろえる」](../audio/volume.md) |

### メタデータとコンテナ

| オプション | 内容 | 説明したページ |
|---|---|---|
| `-metadata` | タグを付ける | [「`-metadata` / `-map_metadata` / `-disposition`: タグを書き換える」](../meta/metadata.md) |
| `-map_metadata` | タグを引き継ぐ入力。`-1` で引き継がない | 同上 |
| `-disposition` | 既定のストリームなどの印 | 同上 |
| `-movflags +faststart` | MP4 の索引を先頭に置く | [「`-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする」](../video/compat.md) |
| `-update 1` | 画像を、連番ではなく一つのファイルに書く | [「`-frames:v` / `-update`: 静止画を取り出す」](../stills/extract.md) |
| `-hls_time` など | HLS の設定 | [「HLS に分割する」](../recipes/hls.md) |

## 本書で扱ったフィルター

| フィルター | 内容 | 説明したページ |
|---|---|---|
| `scale`、`crop`、`pad` | 拡大と縮小、切り抜き、余白 | [「`scale` / `crop` / `pad`: 大きさを変える」](../filters/scale.md) |
| `transpose`、`hflip`、`vflip` | 回転、反転 | 同上 |
| `fps` | フレームレートを変える | [「`-r` / `-fps_mode`: フレームレートを変える」](../video/fps.md) |
| `overlay` | 映像を重ねる | [「`overlay`: 映像を重ねる」](../filters/overlay.md) |
| `drawtext`、`subtitles` | 文字、字幕を焼き込む | [「`drawtext` / `subtitles`: 文字と字幕を焼き込む」](../filters/text.md) |
| `setpts`、`atempo` | 映像、音声の速度を変える | [「`setpts` / `atempo`: 速度を変える」](../filters/speed.md) |
| `reverse`、`areverse` | 逆再生にする | 同上 |
| `split`、`asplit` | 映像、音声を複製する | [「`-filter_complex`: 複数の入力と出力をつなぐ」](../filters/complex.md) |
| `amix` | 音声を混ぜる | 同上 |
| `concat` | つなぐ | [「`concat`: 複数のファイルをつなぐ」](../time/concat.md) |
| `hstack`、`vstack`、`xstack` | 映像を並べる | [「`hstack` / `xstack`: 動画を並べる」](../recipes/stack.md) |
| `tile`、`thumbnail` | 格子に並べる、代表の一枚を選ぶ | [「サムネイルとコンタクトシートを作る」](../recipes/thumbnails.md) |
| `palettegen`、`paletteuse` | GIF のパレットを作る、使う | [「`palettegen` / `paletteuse`: GIF を作る」](../stills/gif.md) |
| `volume`、`loudnorm`、`volumedetect` | 音量を変える、そろえる、測る | [「`volume` / `loudnorm`: 音量をそろえる」](../audio/volume.md) |
| `pan` | チャンネルを組み替える | [「`-ar` / `-ac`: サンプリング周波数とチャンネル数を変える」](../audio/resample.md) |
| `testsrc2`、`smptebars`、`color`、`sine`、`anullsrc` | 映像や音声を生成する | [「`-f lavfi`: テスト用の映像と音声を作る」](../basics/lavfi.md) |
