# youtube-dl から移る人へ

youtube-dl を使ってきた人が yt-dlp に替えると、同じコマンドなのに結果が違う、ということが起きる。ファイル名が変わる。選ばれる形式が変わる。昔のオプションが使えない。yt-dlp は youtube-dl と互換性を保とうとしているが、既定の動きはいくつも変えている。

## 既定の動きの違い

| 項目 | youtube-dl | yt-dlp | 戻す `--compat-options` |
|---|---|---|---|
| ファイル名 | `題名-ID.拡張子` | `題名 [ID].拡張子` | `filename` |
| 既定のセレクタ | `bv+ba/b` | `bv*+ba/b` | `format-spec` |
| 形式の並べ替え | ビットレートを優先 | 解像度とコーデックを優先 | `format-sort` |
| エラーのとき | 止まる | 次の動画へ進む | `abort-on-error` |
| ファイルの更新時刻 | サーバーの時刻にする | しない | `mtime-by-default` |
| `-F` の表 | 簡素な一覧 | 列の多い表 | `list-formats` |
| ライブチャット | 取らない | 字幕の一種として扱う | `no-live-chat` |
| 再生リストの情報のファイル | 書き出さない | 書き出す | `no-playlist-metafiles` |
| YouTube のチャンネルの URL | 「動画」のタブ | すべてのタブ | `no-youtube-channel-redirect` |
| ファイル名の文字の置き換え | 別の規則で置き換える | 全角の文字に置き換える | `filename-sanitization` |
| `--embed-subs` と `--write-subs` | 字幕のファイルを消す | 字幕のファイルを残す | `no-keep-subs` |
| 証明書 | OS のもの | `certifi` があればそれを使う | `no-certifi` |

`--compat-options` には名前を `,` で区切って複数渡せる。

```console
$ yt-dlp --compat-options filename,format-sort URL
```

まとめて指定する名前もある。

| 名前 | 内容 |
|---|---|
| `youtube-dl` | youtube-dl の動きに近づける |
| `youtube-dlc` | youtube-dlc の動きに近づける |
| `2021` から `2025` まで | その年の終わりの時点での、yt-dlp の既定の動きにする |

年の指定は、yt-dlp の更新で既定の動きが変わるのを避けたいときに使う。`--compat-options 2025` と設定ファイルに書いておけば、2026 年以降に変わった既定が、もとのままになる。

`all` という指定もあるが、使ってはいけない。安全のために禁じられた動きまで、もとに戻してしまう。

## youtube-dl の設定ファイル

yt-dlp は youtube-dl の設定ファイルを読まない。設定ファイルを探す場所が違うからである。中身を yt-dlp の場所（`~/.config/yt-dlp/config`）に写す。オプションの大半はそのまま使える。写したあと、`-v` を付けて一度実行し、警告が出ないかを確かめる。

## 名前の変わったオプション

次のオプションはいまも使えるが、新しい書き方がある。古いスクリプトを読むときの手がかりになる。

| 古いオプション | いまの書き方 |
|---|---|
| `--get-title`、`-e` | `--print title` |
| `--get-id` | `--print id` |
| `--get-url`、`-g` | `--print urls` |
| `--get-filename` | `--print filename` |
| `--get-duration` | `--print duration_string` |
| `--get-thumbnail` | `--print thumbnail` |
| `--playlist-start 数` | `-I 数:` |
| `--playlist-end 数` | `-I :数` |
| `--playlist-reverse` | `-I ::-1` |
| `--match-title 正規表現` | `--match-filters "title ~= (?i)正規表現"` |
| `--reject-title 正規表現` | `--match-filters "title !~= (?i)正規表現"` |
| `--min-views 数` | `--match-filters "view_count >=? 数"` |
| `--user-agent UA` | `--add-headers "User-Agent:UA"` |
| `--referer URL` | `--add-headers "Referer:URL"` |
| `--all-subs` | `--sub-langs all --write-subs` |
| `--all-formats` | `-f all` |
| `--id` | `-o "%(id)s.%(ext)s"` |
| `--metadata-from-title 書式` | `--parse-metadata "%(title)s:書式"` |
| `--autonumber-start 数` | `%(autonumber+数)s` |
| `--hls-prefer-native` | `--downloader "m3u8:native"` |
| `--hls-prefer-ffmpeg` | `--downloader "m3u8:ffmpeg"` |
| `--geo-bypass-country 国` | `--xff 国` |
| `--add-metadata` | `--embed-metadata` |
| `--write-srt`、`--srt-lang` | `--write-subs`、`--sub-langs` |
| `--rate-limit` | `--limit-rate`、`-r` |

## 意味の変わった、なくなったオプション

**`-t` は、youtube-dl では `--title` の短い形だった。yt-dlp では `--preset-alias` の短い形で、引数を取る。** 古いスクリプトに `-t` が残っていると、次の引数がプリセットの名前として読まれて、エラーになる。

なくなったオプションと、代わりの書き方は次のとおり。

| なくなったオプション | 代わり |
|---|---|
| `-t`、`--title`、`-l`、`--literal` | `-o "%(title)s-%(id)s.%(ext)s"` |
| `-A`、`--auto-number` | `-o "%(autonumber)s-%(id)s.%(ext)s"` |
| `--avconv-location` | `--ffmpeg-location` |
| `--dump-headers` | `--print-traffic` |
| `--prefer-avconv` | なし。avconv には対応していない |
| `--write-annotations` | なし。アノテーションを持つサイトがなくなった |
| `--sponskrub` | `--sponsorblock-mark all` |
| `--sponskrub-cut` | `--sponsorblock-remove all` |
| `--youtube-skip-dash-manifest` | `--extractor-args "youtube:skip=dash"` |

## 動かす環境の違い

- yt-dlp は Python 3.11 以降が必要になる。youtube-dl が動いていた古い Python では動かない。
- yt-dlp は ffmpeg だけに対応している。avconv は使えない。
- YouTube には JavaScript ランタイムが要る（[「YouTube からダウンロードする」](../youtube/README.md)）。

## Python から使っている場合

`youtube_dl` を読み込んでいるプログラムは、`yt_dlp` に書き換える。クラスの名前（`YoutubeDL`）とオプションの辞書の大半は共通している。ただし、`extract_info` の返り値は JSON にできる辞書とは限らなくなった。JSON に書き出している箇所では、`sanitize_info` を通す（[「Python から使う」](../recipes/python.md)）。
