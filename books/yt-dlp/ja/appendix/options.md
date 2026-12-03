# オプションの早見表

やりたいことから、使うオプションと、説明のあるページを引くための表である。すべてのオプションの一覧は `yt-dlp --help` で表示される。

## 形式と画質

| やりたいこと | オプション | 説明 |
|---|---|---|
| 選べる形式を一覧する | `-F` | [「`-F` / `-f`: 形式を一覧して選ぶ」](../basics/formats.md) |
| 720p までにする | `-S res:720` | [「`-S`: 「最良」の基準を並べ替える」](../format/sort.md) |
| なるべく小さくする | `-S +size,+br` | [「`-S`: 「最良」の基準を並べ替える」](../format/sort.md) |
| 機器を選ばない `mp4` にする | `-t mp4` | [「`--merge-output-format` / `--remux-video` / `--recode-video`: コンテナを決める」](../format/container.md) |
| 特定のコーデックを外す | `-f 'bv*[vcodec!*=av01]+ba/b'` | [「`-f` のフィルター: 条件で形式を絞る」](../format/filter.md) |
| 映像と音声を別々に保存する | `-f 'bv,ba'` | [「`-f`: セレクタで形式を指定する」](../format/selector.md) |
| 音声だけを取り出す | `-x` | [「`-x` / `-t`: 音声だけを取り出す」](../basics/audio.md) |
| MP3 にする | `-t mp3` | [「`-x` / `-t`: 音声だけを取り出す」](../basics/audio.md) |

## 保存先とファイル名

| やりたいこと | オプション | 説明 |
|---|---|---|
| ファイル名の形を決める | `-o テンプレート` | [「`-o`: 出力テンプレートでファイル名を決める」](../output/template.md) |
| 保存先を決める | `-P ディレクトリ` | [「`-P`: 保存先と一時ファイルの置き場所を分ける」](../output/paths.md) |
| 一時ファイルを別の場所に置く | `-P temp:ディレクトリ` | [「`-P`: 保存先と一時ファイルの置き場所を分ける」](../output/paths.md) |
| ファイル名を ASCII だけにする | `--restrict-filenames` | [「`--restrict-filenames` / `--trim-filenames`: ファイル名を制限する」](../output/filenames.md) |
| できるファイル名を確かめる | `--print filename` | [「出力先とファイル名」](../output/README.md) |
| できたファイルのパスを受け取る | `--print after_move:filepath` | [「情報を取り出す」](../print/README.md) |
| 上書きして取り直す | `--force-overwrites` | [「`--restrict-filenames` / `--trim-filenames`: ファイル名を制限する」](../output/filenames.md) |

## 再生リストとチャンネル

| やりたいこと | オプション | 説明 |
|---|---|---|
| 番号で一部を選ぶ | `-I 1:5` | [「`-I`: 再生リストの一部だけを取る」](../playlist/items.md) |
| 動画と再生リストの両方を指す URL で、動画だけを取る | `--no-playlist` | [「再生リストとチャンネル」](../playlist/README.md) |
| 投稿日で絞る | `--dateafter 日付` | [「`--match-filters` / `--dateafter`: 条件に合う動画だけを取る」](../playlist/filter.md) |
| 長さや題名で絞る | `--match-filters 条件` | [「`--match-filters` / `--dateafter`: 条件に合う動画だけを取る」](../playlist/filter.md) |
| 取得済みの動画を飛ばす | `--download-archive ファイル` | [「`--download-archive`: 新しい動画だけを取る」](../playlist/archive.md) |
| 中身の一覧だけを取る | `--flat-playlist` | [「`--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す」](../playlist/flat.md) |
| URL をファイルから読む | `-a ファイル` | [「`--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す」](../playlist/flat.md) |

## 字幕、サムネイル、メタデータ

| やりたいこと | オプション | 説明 |
|---|---|---|
| 字幕をファイルにする | `--write-subs --sub-langs ja` | [「`--write-subs` / `--embed-subs`: 字幕を取る」](../meta/subs.md) |
| 字幕を動画に埋め込む | `--embed-subs` | [「`--write-subs` / `--embed-subs`: 字幕を取る」](../meta/subs.md) |
| 自動生成の字幕を取る | `--write-auto-subs` | [「`--write-subs` / `--embed-subs`: 字幕を取る」](../meta/subs.md) |
| サムネイルを埋め込む | `--embed-thumbnail` | [「`--embed-thumbnail` / `--embed-metadata`: サムネイルとタグを埋め込む」](../meta/embed.md) |
| 題名や投稿者をタグに書く | `--embed-metadata` | [「`--embed-thumbnail` / `--embed-metadata`: サムネイルとタグを埋め込む」](../meta/embed.md) |
| 題名を書き換える | `--replace-in-metadata` | [「`--parse-metadata` / `--replace-in-metadata`: メタデータを書き換える」](../meta/parse.md) |
| すべての情報を JSON で残す | `--write-info-json` | [「`-j` / `-J` / `--write-info-json`: JSON で受け取る」](../print/json.md) |

## 動画の一部

| やりたいこと | オプション | 説明 |
|---|---|---|
| 時間を指定して一部だけを取る | `--download-sections '*1:00-2:00'` | [「動画の一部を扱う」](../sections/README.md) |
| チャプターごとのファイルに分ける | `--split-chapters` | [「`--split-chapters` / `--remove-chapters`: チャプターで分ける、削る」](../sections/chapters.md) |
| スポンサーの区間を取り除く | `--sponsorblock-remove sponsor` | [「`--sponsorblock-mark` / `--sponsorblock-remove`: スポンサー区間を扱う」](../sections/sponsorblock.md) |
| 切れ目を正確にする | `--force-keyframes-at-cuts` | [「動画の一部を扱う」](../sections/README.md) |

## 確かめる、調べる

| やりたいこと | オプション | 説明 |
|---|---|---|
| ダウンロードせずに試す | `-s` | [「`-s` / `--skip-download`: ダウンロードせずに確かめる」](../print/simulate.md) |
| フィールドの値を表示する | `-O フィールド` | [「情報を取り出す」](../print/README.md) |
| 情報を JSON で出力する | `-j` | [「`-j` / `-J` / `--write-info-json`: JSON で受け取る」](../print/json.md) |
| 詳しいログを出す | `-v` | [「`-v`: うまくいかないときに調べる」](../network/debug.md) |
| 設定ファイルを無視する | `--ignore-config` | [「設定ファイル」](../config/README.md) |

## 通信

| やりたいこと | オプション | 説明 |
|---|---|---|
| プロキシを通す | `--proxy URL` | [「通信の調整と不調の調べ方」](../network/README.md) |
| ブラウザーの Cookie を使う | `--cookies-from-browser firefox` | [「ログインが必要な動画」](../auth/README.md) |
| 速度を制限する | `-r 2M` | [「`-r` / `--sleep-interval`: 速度と間隔を抑える」](../network/rate.md) |
| 要求のあいだに待つ | `-t sleep` | [「`-r` / `--sleep-interval`: 速度と間隔を抑える」](../network/rate.md) |
| 再試行の回数を増やす | `-R 回数` | [「`-R` / `-N` / `--downloader`: 再試行と並列ダウンロード」](../network/retry.md) |
| 断片を並列に取得する | `-N 4` | [「`-R` / `-N` / `--downloader`: 再試行と並列ダウンロード」](../network/retry.md) |
| JavaScript ランタイムを指定する | `--js-runtimes node` | [「YouTube からダウンロードする」](../youtube/README.md) |

## 本書で扱わなかったオプション

次のオプションは本文では説明していない。

| オプション | 内容 |
|---|---|
| `--live-from-start` | ライブ配信を、配信の最初からダウンロードする。実験的な機能で、対応するサイトは限られる |
| `--wait-for-video 秒` | 配信予定の動画が始まるまで、指定した間隔で確かめながら待つ |
| `--mark-watched` | ダウンロードした動画を、サイトの側で視聴済みにする。ログインが要る |
| `--concat-playlist` | 再生リストの動画を一本につなぐ |
| `--write-link` | 動画のページへのショートカットのファイルを作る |
| `--xattrs` | メタデータを、ファイルの拡張属性に書く |
| `--mtime` | ファイルの更新時刻を、サーバーが示す時刻にする |
| `--use-extractors 名前` | 使う extractor を限定する |
| `--color` | 出力に色を付けるかを決める |
| `--enable-file-urls` | `file://` の URL を受け付ける。安全のため、既定では無効 |
