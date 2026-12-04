# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [coreutils とはなにか](intro/README.md)
  - [動作環境](intro/environment.md)
  - [coreutils の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`ls` / `cat` / `head` / `tail`: ファイルを見る](basics/look.md)
  - [`cp` / `mv` / `rm` / `mkdir`: ファイルを動かす](basics/move.md)
  - [`sort` / `uniq` / `cut` / `wc`: パイプでつなぐ](basics/pipe.md)
- [共通の約束](common/README.md)
  - [`--` / `-` / `--help`: 引数の読み方](common/args.md)
  - [終了ステータス](common/exit.md)
  - [ロケールと照合順序](common/locale.md)
  - [`-h` / `--si` / `--block-size`: サイズの単位](common/units.md)
  - [`-H` / `-L` / `-P`: シンボリックリンクの扱い](common/symlinks.md)

## 第 2 部 使い方

- [ファイルの中身を見る](view/README.md)
  - [`cat` / `tac` / `nl`: 全体を出す](view/cat.md)
  - [`head` / `tail`: 先頭と末尾を出す](view/head-tail.md)
  - [`wc` / `od`: 数える、バイト列を読む](view/wc-od.md)
- [並べ替えと重複](order/README.md)
  - [`sort`: 行を並べ替える](order/sort.md)
  - [`uniq` / `comm` / `join`: 重複と突き合わせ](order/uniq-comm.md)
- [切り出しと整形](shape/README.md)
  - [`cut` / `paste` / `tr`: 列と文字を扱う](shape/cut-paste-tr.md)
  - [`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける](shape/fold-split.md)
- [ファイルの操作](files/README.md)
  - [`cp` / `mv` / `rm`: コピーする、移す、消す](files/cp-mv-rm.md)
  - [`ln`: リンクを作る](files/ln.md)
  - [`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する](files/mkdir-mktemp.md)
- [一覧と属性](attrs/README.md)
  - [`ls`: 一覧を表示する](attrs/ls.md)
  - [`stat` / `touch`: 詳しく調べる、時刻を変える](attrs/stat-touch.md)
  - [`chmod` / `chown` / `chgrp`: 権限と所有者を変える](attrs/chmod-chown.md)
- [システムの状態](system/README.md)
  - [`df` / `du`: ディスクの空きと使用量](system/df-du.md)
  - [`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報](system/id-uname.md)
- [スクリプトの部品](script/README.md)
  - [`test` / `expr`: 条件を判定する、計算する](script/test-expr.md)
  - [`printf` / `echo` / `seq` / `shuf`: 出力を作る](script/printf-seq.md)
  - [`date`: 日付と時刻を扱う](script/date.md)
  - [`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する](script/timeout-env.md)
- [ハッシュとエンコード](hash/README.md)
  - [`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化](hash/checksum-base64.md)

## 第 3 部 レシピ

- [レシピ](recipes/README.md)
  - [アクセスログから上位を集計する](recipes/log-top.md)
  - [途中で止まっても壊さない更新](recipes/safe-tmp.md)
  - [ディレクトリの内容を記録して、あとで比べる](recipes/manifest.md)

## 付録

- [uutils との違い](appendix/uutils.md)
- [コマンド索引](appendix/commands.md)
- [環境変数](appendix/env.md)
