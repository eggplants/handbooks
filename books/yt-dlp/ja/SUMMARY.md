# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`yt-dlp` とはなにか](intro/what.md)
  - [動作環境](intro/requirements.md)
  - [`yt-dlp` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [URL を渡してダウンロードする](basics/download.md)
  - [`-F` / `-f`: 形式を一覧して選ぶ](basics/formats.md)
  - [`-x` / `-t`: 音声だけを取り出す](basics/audio.md)

## 第 2 部 使い方

- [形式の選択](format/README.md)
  - [`-f`: セレクタで形式を指定する](format/selector.md)
  - [`-f` のフィルター: 条件で形式を絞る](format/filter.md)
  - [`-S`: 「最良」の基準を並べ替える](format/sort.md)
  - [`--merge-output-format` / `--remux-video` / `--recode-video`: コンテナを決める](format/container.md)
- [出力先とファイル名](output/README.md)
  - [`-o`: 出力テンプレートでファイル名を決める](output/template.md)
  - [`-P`: 保存先と一時ファイルの置き場所を分ける](output/paths.md)
  - [`--restrict-filenames` / `--trim-filenames`: ファイル名を制限する](output/filenames.md)
- [再生リストとチャンネル](playlist/README.md)
  - [`-I`: 再生リストの一部だけを取る](playlist/items.md)
  - [`--match-filters` / `--dateafter`: 条件に合う動画だけを取る](playlist/filter.md)
  - [`--download-archive`: 新しい動画だけを取る](playlist/archive.md)
  - [`--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す](playlist/flat.md)
- [字幕とメタデータ](meta/README.md)
  - [`--write-subs` / `--embed-subs`: 字幕を取る](meta/subs.md)
  - [`--embed-thumbnail` / `--embed-metadata`: サムネイルとタグを埋め込む](meta/embed.md)
  - [`--parse-metadata` / `--replace-in-metadata`: メタデータを書き換える](meta/parse.md)
- [動画の一部を扱う](sections/README.md)
  - [`--split-chapters` / `--remove-chapters`: チャプターで分ける、削る](sections/chapters.md)
  - [`--sponsorblock-mark` / `--sponsorblock-remove`: スポンサー区間を扱う](sections/sponsorblock.md)
- [情報を取り出す](print/README.md)
  - [`-j` / `-J` / `--write-info-json`: JSON で受け取る](print/json.md)
  - [`-s` / `--skip-download`: ダウンロードせずに確かめる](print/simulate.md)
- [設定ファイル](config/README.md)
  - [`--alias` / `-t`: オプションの組に名前を付ける](config/alias.md)
- [ログインが必要な動画](auth/README.md)
  - [`--netrc` / `-u`: ID とパスワードでログインする](auth/netrc.md)
- [YouTube からダウンロードする](youtube/README.md)
  - [`--extractor-args`: クライアントと PO Token を指定する](youtube/clients.md)
- [通信の調整と不調の調べ方](network/README.md)
  - [`-r` / `--sleep-interval`: 速度と間隔を抑える](network/rate.md)
  - [`-R` / `-N` / `--downloader`: 再試行と並列ダウンロード](network/retry.md)
  - [`-v`: うまくいかないときに調べる](network/debug.md)

## 第 3 部 レシピ

- [再生リストをタグ付きの音声ファイルにする](recipes/music.md)
- [チャンネルの新着を定期的に取る](recipes/cron.md)
- [`jq` で再生リストを集計する](recipes/jq.md)
- [標準出力に流してほかのコマンドに渡す](recipes/stdout.md)
- [`--exec`: ダウンロードのあとにコマンドを実行する](recipes/exec.md)
- [Python から使う](recipes/python.md)

## 付録

- [オプションの早見表](appendix/options.md)
- [出力テンプレートのフィールド](appendix/fields.md)
- [設定ファイルと環境変数の一覧](appendix/config.md)
- [youtube-dl から移る人へ](appendix/youtube-dl.md)
