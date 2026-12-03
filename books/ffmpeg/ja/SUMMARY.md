# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`ffmpeg` とはなにか](intro/what.md)
  - [動作環境](intro/requirements.md)
  - [`ffmpeg` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`ffmpeg -i`: 形式を変換する](basics/convert.md)
  - [`ffprobe`: ファイルの中身を調べる](basics/probe.md)
  - [`-c copy`: 再エンコードせずに詰め替える](basics/copy.md)
  - [`-f lavfi`: テスト用の映像と音声を作る](basics/lavfi.md)
  - [`-hide_banner` / `-loglevel` / `-stats`: ログと進捗を読む](basics/log.md)

## 第 2 部 使い方

- [コマンドラインの組み立て](cli/README.md)
  - [ストリーム指定子: `-c:v` の `:v` を読む](cli/specifiers.md)
  - [`-map`: 出力に入れるストリームを選ぶ](cli/map.md)
  - [`-codecs` / `-formats` / `-h`: 使える機能を調べる](cli/help.md)
- [時間で切る・つなぐ](time/README.md)
  - [`-ss` / `-t` / `-to`: 範囲を切り出す](time/trim.md)
  - [キーフレームと `-c copy`: 切り口がずれる理由](time/keyframes.md)
  - [`concat`: 複数のファイルをつなぐ](time/concat.md)
- [映像をエンコードする](video/README.md)
  - [`libx264` / `libx265`: `-crf` と `-preset` で品質を決める](video/x264.md)
  - [`-b:v` / `-pass`: ビットレートを指定する](video/bitrate.md)
  - [`libsvtav1` / `libvpx-vp9`: AV1 と VP9 にする](video/av1.md)
  - [`-pix_fmt` / `-movflags +faststart`: どこでも再生できる MP4 にする](video/compat.md)
  - [`-r` / `-fps_mode`: フレームレートを変える](video/fps.md)
  - [ハードウェアエンコーダー](video/hardware.md)
- [音声をエンコードする](audio/README.md)
  - [`aac` / `libopus` / `libmp3lame`: コーデックとビットレートを選ぶ](audio/codecs.md)
  - [`-ar` / `-ac`: サンプリング周波数とチャンネル数を変える](audio/resample.md)
  - [`volume` / `loudnorm`: 音量をそろえる](audio/volume.md)
- [フィルター](filters/README.md)
  - [`scale` / `crop` / `pad`: 大きさを変える](filters/scale.md)
  - [`-filter_complex`: 複数の入力と出力をつなぐ](filters/complex.md)
  - [`overlay`: 映像を重ねる](filters/overlay.md)
  - [`drawtext` / `subtitles`: 文字と字幕を焼き込む](filters/text.md)
  - [`setpts` / `atempo`: 速度を変える](filters/speed.md)
- [字幕とメタデータ](meta/README.md)
  - [`-c:s`: 字幕を入れる・取り出す](meta/subtitles.md)
  - [`-metadata` / `-map_metadata` / `-disposition`: タグを書き換える](meta/metadata.md)
- [画像と連番](stills/README.md)
  - [`-frames:v` / `-update`: 静止画を取り出す](stills/extract.md)
  - [`-framerate` / `-pattern_type`: 連番の画像から動画を作る](stills/sequence.md)
  - [`palettegen` / `paletteuse`: GIF を作る](stills/gif.md)
- [`ffprobe` で詳しく調べる](probe/README.md)
  - [`-show_entries` / `-of`: 必要な項目だけを取り出す](probe/entries.md)
  - [`-show_frames` / `-show_packets`: フレームとパケットを見る](probe/frames.md)
- [`ffplay`: 再生して確かめる](ffplay.md)

## 第 3 部 レシピ

- [ウェブ向けの MP4 を作る](recipes/web-mp4.md)
- [音声を取り出す・差し替える](recipes/audio.md)
- [サムネイルとコンタクトシートを作る](recipes/thumbnails.md)
- [`hstack` / `xstack`: 動画を並べる](recipes/stack.md)
- [HLS に分割する](recipes/hls.md)
- [ディレクトリの動画をまとめて変換する](recipes/batch.md)

## 付録

- [よく使うオプションの一覧](appendix/options.md)
- [時間・大きさ・色の書き方](appendix/syntax.md)
- [環境変数](appendix/env.md)
