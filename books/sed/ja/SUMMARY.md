# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`sed` とはなにか](intro/what-is-sed.md)
  - [動作環境](intro/environment.md)
  - [`sed` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`s`: 文字列を置換する](basics/substitute.md)
  - [`-n` / `p`: 必要な行だけを出力する](basics/print.md)
  - [`-i`: ファイルを書き換える](basics/in-place.md)

## 第 2 部 使い方

- [実行のしくみ: パターン空間とサイクル](cycle/README.md)
  - [コマンドは上から順に実行される](cycle/order.md)
- [アドレス: 処理する行を選ぶ](address/README.md)
  - [行番号と `$`](address/number.md)
  - [`/regexp/`: パターンに合う行](address/regexp.md)
  - [範囲指定](address/range.md)
  - [`!`: 条件を反転する](address/negate.md)
- [`s`: 置換](subst/README.md)
  - [`&` / `\1`: 一致した文字列を置き換えに使う](subst/replacement.md)
  - [フラグ: 置換の範囲と挙動を変える](subst/flags.md)
  - [`\U` / `\L` / `\u` / `\l` / `\E`: 大文字と小文字を変換する](subst/case.md)
- [正規表現](regex/README.md)
  - [BRE と ERE の記号](regex/bre-ere.md)
  - [文字クラスと GNU の拡張記法](regex/classes.md)
  - [日本語と文字コードの注意](regex/multibyte.md)
- [行を操作するコマンド](commands/README.md)
  - [`a` / `i` / `c`: 行の追加と置き換え](commands/ins.md)
  - [`y`: 文字を一対一で置き換える](commands/translate.md)
  - [`r` / `R` / `w` / `W`: ファイルを読み書きする](commands/files.md)
  - [`q` / `Q`: 途中で終了する](commands/quit.md)
  - [`=` / `l` / `F`: 行番号と見えない文字を調べる](commands/inspect.md)
- [ホールド空間と複数行](hold/README.md)
  - [`h` / `H` / `g` / `G` / `x`: ホールド空間を使う](hold/hold-space.md)
  - [`n` / `N` / `D` / `P`: 複数行を扱う](hold/multiline.md)
  - [`b` / `t` / `T`: ラベルと分岐](hold/branch.md)
- [入出力とオプション](io/README.md)
  - [`-s`: ファイルごとに処理する](io/separate.md)
  - [`-z`: NUL 区切りのデータを処理する](io/null-data.md)
  - [`-u`: 出力を待たずに流す](io/unbuffered.md)
  - [`--posix` / `--sandbox`: 動作を制限する](io/modes.md)
  - [終了ステータス](io/exit-status.md)
- [スクリプトを書く](script/README.md)
  - [`-f`: スクリプトをファイルに書く](script/file.md)
  - [シェルの変数と引用符](script/shell.md)

## 第 3 部 レシピ

- [レシピ](recipes/README.md)
  - [設定ファイルの値を書き換える](recipes/config.md)
  - [ログから必要な部分を取り出す](recipes/log.md)
  - [継続行を 1 行につなぐ](recipes/join.md)
  - [マーカーの間を取り出して差し替える](recipes/block.md)
  - [空白と空行を整える](recipes/cleanup.md)
  - [複数のファイルをまとめて書き換える](recipes/bulk.md)

## 付録

- [オプション一覧](appendix/options.md)
- [コマンド一覧](appendix/commands.md)
- [POSIX と BSD の `sed` との違い](appendix/portability.md)
