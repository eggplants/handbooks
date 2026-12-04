# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`gawk` とはなにか](intro/what.md)
  - [動作環境](intro/requirements.md)
  - [`gawk` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [パターンとアクション: 条件に合う行だけを処理する](basics/pattern-action.md)
  - [レコードとフィールド: 行と列を `$1` や `NF` で扱う](basics/fields.md)
  - [`BEGIN` / `END`: 集計の最初の一歩](basics/summary.md)

## 第 2 部 使い方

- [プログラムの渡し方](invoke/README.md)
  - [`-f` / `-v` / `-F`: プログラムと変数と区切りを渡す](invoke/options.md)
  - [シバンと `ARGV`: スクリプトにして引数を受け取る](invoke/script.md)
- [入力: レコードとフィールド](input/README.md)
  - [`RS` / `FS`: レコードとフィールドの区切りを変える](input/separators.md)
  - [`--csv` / `FPAT` / `FIELDWIDTHS`: CSV と固定幅を読む](input/csv.md)
  - [`getline`: プログラムの中から入力を読む](input/getline.md)
  - [`BEGINFILE` / `ENDFILE`: ファイルごとの処理](input/files.md)
- [パターン](pattern/README.md)
  - [正規表現: 行をパターンで選ぶ](pattern/regexp.md)
  - [範囲パターン: 開始行から終了行までを選ぶ](pattern/range.md)
- [変数と式](expr/README.md)
  - [文字列と数値: 比較と型の決まり方](expr/types.md)
  - [演算子: 優先順位と、つなぎ方の落とし穴](expr/operators.md)
- [配列](array/README.md)
  - [連想配列: `in` と `delete`](array/basic.md)
  - [`PROCINFO["sorted_in"]` / `asort` / `asorti`: 並べ替える](array/sort.md)
  - [配列の配列](array/nested.md)
- [出力](output/README.md)
  - [`print` / `printf`: 書式を決めて出力する](output/printf.md)
  - [リダイレクトとパイプ: `close()` で閉じる](output/redirect.md)
  - [`system()` / `|&`: ほかのコマンドと話す](output/coprocess.md)
- [関数](function/README.md)
  - [組み込み関数: 文字列と時間](function/builtin.md)
  - [`match` / `gensub` / `patsplit`: 正規表現の結果を取り出す](function/regexp.md)
  - [ユーザー定義関数と `@include`](function/user.md)
- [`gawk` の拡張](ext/README.md)
  - [`-i inplace`: ファイルを書き換える](ext/inplace.md)
  - [`@namespace` / `--sandbox`: 名前空間と実行の制限](ext/namespace.md)
  - [`--lint` / `--profile` / `--debug`: 調べる](ext/debug.md)
  - [`-M`: 任意精度で計算する](ext/mpfr.md)
  - [`@load`: 拡張ライブラリを使う](ext/load.md)

## 第 3 部 レシピ

- [レシピ](recipes/README.md)
  - [アクセスログを集計する](recipes/log.md)
  - [CSV を集計する](recipes/csv.md)
  - [重複を除く、転置する、2 つのファイルを突き合わせる](recipes/text.md)
  - [ほかのコマンドと組み合わせる](recipes/combine.md)

## 付録

- [付録](appendix/README.md)
  - [組み込み変数の一覧](appendix/variables.md)
  - [オプションの一覧](appendix/options.md)
  - [`mawk` や BusyBox の awk との違い](appendix/others.md)
