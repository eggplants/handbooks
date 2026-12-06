# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`rg` とはなにか](intro/what-is-ripgrep.md)
  - [動作環境](intro/requirements.md)
  - [`rg` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`rg PATTERN`: カレントディレクトリを検索する](basics/search.md)
  - [検索先: ファイル、ディレクトリ、標準入力](basics/paths.md)
  - [端末とパイプで出力の形が変わる](basics/output-format.md)
  - [終了コード](basics/exit-status.md)

## 第 2 部 検索する

- [パターン](pattern/README.md)
  - [`-e` / `-f`: 複数のパターンを渡す](pattern/multiple.md)
  - [`-F`: 文字列として探す](pattern/fixed-strings.md)
  - [`-i` / `-S` / `-s`: 大文字小文字の扱いを決める](pattern/case.md)
  - [`-w` / `-x` / `-v`: 一致の条件を変える](pattern/match-conditions.md)
  - [正規表現の構文](pattern/regex.md)
  - [Unicode と日本語の検索](pattern/unicode.md)
  - [`-U`: 複数行にまたがって探す](pattern/multiline.md)
  - [`-P`: 先読みと後方参照を使う](pattern/pcre2.md)
- [探す対象を絞る](filter/README.md)
  - [自動の絞り込み](filter/automatic.md)
  - [`.gitignore` / `.ignore` / `.rgignore`: 無視ファイルの優先順位](filter/ignore-files.md)
  - [`-u`: 絞り込みを段階的に外す](filter/unrestricted.md)
  - [`-g` / `-G` / `--iglob`: glob で絞る](filter/glob.md)
  - [`-t` / `-T`: ファイルタイプで絞る](filter/type.md)
  - [`--type-add` / `--type-clear`: ファイルタイプを定義する](filter/type-define.md)
  - [`-.` / `-L` / `-d` / `--max-filesize`: たどる範囲を調整する](filter/walk.md)
  - [`--files` / `--in`: 検索対象の一覧を扱う](filter/files.md)
  - [`--debug`: 外れた理由を調べる](filter/debug.md)
- [結果を見せる](output/README.md)
  - [`-A` / `-B` / `-C`: 前後の行を表示する](output/context.md)
  - [`-o` / `-r`: 一致した部分を取り出して置き換える](output/replace.md)
  - [`--heading` / `--column` / `--vimgrep` / `-p`: 表示の形を変える](output/layout.md)
  - [`-c` / `-l` / `--files-without-match` / `-q`: 件数と有無だけを出す](output/summary.md)
  - [`--json`: 結果を JSON Lines で出力する](output/json.md)
  - [`--color` / `--colors`: 色を決める](output/color.md)
  - [`--sort` / `--sortr`: 並び順を決める](output/sort.md)
  - [`--hyperlink-format`: パスをリンクにする](output/hyperlink.md)
  - [`-M` / `-m` / `--trim` / `--stats`: 出力の量を抑える](output/limits.md)
- [文字コードとバイナリ](encoding/README.md)
  - [`-E`: UTF-8 以外の文字コードを検索する](encoding/encoding.md)
  - [`--binary` / `-a`: バイナリファイルを扱う](encoding/binary.md)
  - [`--crlf` / `--null-data`: 行の区切りを変える](encoding/line-terminator.md)
- [検索前の変換](preprocess/README.md)
  - [`-z`: 圧縮ファイルを検索する](preprocess/search-zip.md)
  - [`--pre` / `--pre-glob`: 任意のコマンドで変換する](preprocess/pre.md)

## 第 3 部 設定と運用

- [設定ファイル](config/README.md)
  - [`RIPGREP_CONFIG_PATH`: 設定ファイルを読み込む](config/rc-file.md)
  - [設定ファイルとコマンドラインの優先順位](config/precedence.md)
- [速度と資源](performance/README.md)
  - [`rg` が速い理由](performance/why-fast.md)
  - [`-j` / `RIPGREP_THREADS`: スレッド数を決める](performance/threads.md)
  - [`--mmap` / `--regex-size-limit` / `--dfa-size-limit`: メモリの使い方を調整する](performance/limits.md)
  - [PCRE2 を使うと速さはどう変わるか](performance/pcre2-speed.md)
- [シェルとの連携](shell/README.md)
  - [`--generate`: 補完と man ページを生成する](shell/completion.md)
  - [`rg` が別のコマンドになっているとき](shell/alias.md)

## 第 4 部 レシピ

- [レシピ](recipes/README.md)
  - [`xargs` と `sed` で一括置換する](recipes/replace-files.md)
  - [`--vimgrep` でエディターへ渡す](recipes/vimgrep.md)
  - [`--json` と `jq` で集計する](recipes/json-jq.md)
  - [`grep` / `git grep` から移る](recipes/from-grep.md)
  - [結果が出ないときの調べ方](recipes/no-results.md)

## 付録

- [オプション一覧](appendix/options.md)
- [環境変数](appendix/environment.md)
- [終了コード](appendix/exit-status.md)
- [非推奨のオプション](appendix/deprecated.md)
