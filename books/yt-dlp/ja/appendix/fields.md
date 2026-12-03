# 出力テンプレートのフィールド

出力テンプレート（`-o`）、`--print`、`--match-filters`、`--exec` で使えるフィールドの一覧である。どのフィールドに値が入るかは、サイトと動画によって違う。その動画で使えるフィールドは、`yt-dlp -j URL | jq 'keys'` で確かめられる。書式は[「`-o`: 出力テンプレートでファイル名を決める」](../output/template.md)で説明した。

## 動画そのもの

| フィールド | 型 | 内容 |
|---|---|---|
| `id` | 文字列 | 動画の ID |
| `title` | 文字列 | 題名 |
| `fulltitle` | 文字列 | ライブ配信の時刻などを含まない題名 |
| `alt_title` | 文字列 | 別の題名 |
| `description` | 文字列 | 説明文 |
| `display_id` | 文字列 | ID の別の表記 |
| `ext` | 文字列 | 拡張子 |
| `duration` | 数値 | 長さ（秒） |
| `duration_string` | 文字列 | 長さ（`HH:mm:ss`） |
| `webpage_url` | 文字列 | 動画のページの URL |
| `original_url` | 文字列 | コマンドに渡した URL |
| `license` | 文字列 | ライセンスの名前 |
| `age_limit` | 数値 | 年齢の制限 |
| `categories` | リスト | カテゴリ |
| `tags` | リスト | タグ |
| `location` | 文字列 | 撮影された場所 |
| `media_type` | 文字列 | サイトによる分類（`episode`、`clip` など） |

## 投稿者とチャンネル

| フィールド | 型 | 内容 |
|---|---|---|
| `uploader` | 文字列 | 投稿者の名前 |
| `uploader_id` | 文字列 | 投稿者の ID |
| `uploader_url` | 文字列 | 投稿者のページの URL |
| `channel` | 文字列 | チャンネルの名前 |
| `channel_id` | 文字列 | チャンネルの ID |
| `channel_url` | 文字列 | チャンネルの URL |
| `channel_follower_count` | 数値 | チャンネルの登録者の数 |
| `channel_is_verified` | 真偽 | チャンネルが認証されているか |
| `creators` | リスト | 作者 |

## 日付

日付は UTC の `YYYYMMDD` で、タイムスタンプは UNIX 時間である。

| フィールド | 型 | 内容 |
|---|---|---|
| `upload_date` | 文字列 | 投稿日 |
| `timestamp` | 数値 | 見られるようになった時刻 |
| `release_date` | 文字列 | 公開日 |
| `release_timestamp` | 数値 | 公開された時刻 |
| `release_year` | 数値 | 公開された年 |
| `modified_date` | 文字列 | 最後に変更された日 |
| `modified_timestamp` | 数値 | 最後に変更された時刻 |
| `epoch` | 数値 | 抽出が終わった時刻 |

## 数

| フィールド | 型 | 内容 |
|---|---|---|
| `view_count` | 数値 | 再生数 |
| `like_count` | 数値 | 高評価の数 |
| `comment_count` | 数値 | コメントの数 |
| `repost_count` | 数値 | 再投稿の数 |
| `save_count` | 数値 | 保存された回数 |
| `concurrent_view_count` | 数値 | いま視聴している人数 |
| `average_rating` | 数値 | 評価の平均 |

## 状態

| フィールド | 型 | 内容 |
|---|---|---|
| `live_status` | 文字列 | `not_live`、`is_live`、`is_upcoming`、`was_live`、`post_live` のどれか |
| `is_live` | 真偽 | 配信中か |
| `was_live` | 真偽 | もとはライブ配信だったか |
| `availability` | 文字列 | `public`、`unlisted`、`private`、`needs_auth`、`subscriber_only`、`premium_only` のどれか |
| `playable_in_embed` | 文字列 | 埋め込みで再生できるか |

## 選ばれた形式

`-F` の表の列にあたるフィールドで、形式のフィルター（[「`-f` のフィルター: 条件で形式を絞る」](../format/filter.md)）にも使える。

| フィールド | 型 | 内容 |
|---|---|---|
| `format_id` | 文字列 | 形式の ID |
| `format` | 文字列 | 形式の説明 |
| `format_note` | 文字列 | 形式についての補足 |
| `resolution` | 文字列 | 解像度 |
| `width`、`height` | 数値 | 幅と高さ |
| `fps` | 数値 | フレームレート |
| `vcodec`、`acodec` | 文字列 | 映像と音声のコーデック |
| `tbr`、`vbr`、`abr` | 数値 | 全体、映像、音声のビットレート（kbps） |
| `asr` | 数値 | 音声のサンプリング周波数 |
| `audio_channels` | 数値 | 音声のチャンネル数 |
| `filesize` | 数値 | ファイルサイズ（バイト） |
| `filesize_approx` | 数値 | ファイルサイズの概算 |
| `protocol` | 文字列 | 取得の方法 |
| `container` | 文字列 | コンテナの種類 |
| `dynamic_range` | 文字列 | ダイナミックレンジ |
| `language` | 文字列 | 言語 |

## 再生リスト

| フィールド | 型 | 内容 |
|---|---|---|
| `playlist` | 文字列 | 再生リストの題名。なければ ID |
| `playlist_id` | 文字列 | 再生リストの ID |
| `playlist_title` | 文字列 | 再生リストの題名 |
| `playlist_index` | 数値 | 再生リストの中での番号 |
| `playlist_autonumber` | 数値 | ダウンロードする動画のなかでの通し番号 |
| `playlist_count` | 数値 | 再生リストの本数 |
| `n_entries` | 数値 | 取得の対象になった本数 |
| `playlist_uploader` | 文字列 | 再生リストの作成者 |
| `playlist_uploader_id` | 文字列 | 再生リストの作成者の ID |
| `playlist_channel` | 文字列 | 再生リストのチャンネルの名前 |
| `playlist_channel_id` | 文字列 | 再生リストのチャンネルの ID |
| `playlist_webpage_url` | 文字列 | 再生リストのページの URL |

## 番号と extractor

| フィールド | 型 | 内容 |
|---|---|---|
| `autonumber` | 数値 | ダウンロードのたびに増える番号。五桁に 0 で埋められる |
| `video_autonumber` | 数値 | 動画ごとに増える番号 |
| `extractor` | 文字列 | extractor の名前 |
| `extractor_key` | 文字列 | extractor のキー |
| `webpage_url_domain` | 文字列 | 動画のページのドメイン |
| `webpage_url_basename` | 文字列 | 動画のページの URL の最後の部分 |

## チャプター、シリーズ、音楽

これらは、サイトがその情報を持っているときだけ値が入る。

| フィールド | 型 | 内容 |
|---|---|---|
| `chapter`、`chapter_number`、`chapter_id` | | 動画が属するチャプターの題名、番号、ID |
| `series`、`series_id` | 文字列 | シリーズの題名と ID |
| `season`、`season_number`、`season_id` | | シーズンの題名、番号、ID |
| `episode`、`episode_number`、`episode_id` | | エピソードの題名、番号、ID |
| `track`、`track_number`、`track_id` | | 曲名、曲の番号、ID |
| `artists`、`artist` | リスト、文字列 | アーティスト |
| `album`、`album_type` | 文字列 | アルバムの題名と種類 |
| `album_artists`、`album_artist` | リスト、文字列 | アルバムのアーティスト |
| `genres`、`genre` | リスト、文字列 | ジャンル |
| `composers`、`composer` | リスト、文字列 | 作曲者 |
| `disc_number` | 数値 | ディスクの番号 |

リストと文字列の両方があるフィールドでは、文字列のほうは、リストをカンマと空白でつないだものになる。

## 特定の場面でだけ使えるフィールド

| フィールド | 使える場面 | 内容 |
|---|---|---|
| `section_title`、`section_number`、`section_start`、`section_end` | `--download-sections` と、`--split-chapters` の `chapter:` | 区間の題名、番号、開始、終了 |
| `filepath` | `post_process` と `after_move` の時点 | できたファイルの絶対パス |
| `filename` | `--print` | 出力テンプレートから決まるファイル名 |
| `urls` | `--print` | 選ばれた形式のデータの URL |
| `formats_table` | `--print` | `-F` と同じ表 |
| `subtitles_table`、`automatic_captions_table` | `--print` | 字幕の表 |
| `thumbnails_table` | `--print` | サムネイルの表 |
| `start_time`、`end_time`、`category`、`categories`、`name`、`category_names`、`type` | `--sponsorblock-chapter-title` | SponsorBlock の区間の情報 |
