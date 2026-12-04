# uutils との違い

本書の各章の「uutils では」の小節に出た違いを、ここに一覧にまとめる。すべて、GNU coreutils 9.12 と uutils 0.13.0（`x86_64-unknown-linux-gnu` 版）を、同じコンテナで動かして確かめた。バージョンが上がれば、差は変わる。Ubuntu 26.04 が配るのは uutils 0.10.0（`rust-coreutils` パッケージ）なので、そこでは、ここに挙げた以外の差も起こりうる。

uutils のプロジェクトは README で「GNU との違いはバグとして扱う」と明言している。違いは将来直る可能性があるものと、設計上の方針（エラー表示の改善など）として残るものに分かれる。出力と終了ステータスは GNU に合わせ、エラーメッセージは別の方針で改善する、というのが README の説明である。

## 実装の形

| 項目 | GNU 9.12 | uutils 0.13.0 |
|---|---|---|
| 実行ファイル | コマンドごとに別々 | `coreutils` という 1 つ（マルチコールバイナリ）。シンボリックリンクの名前でも呼べる |
| 既定のビルドで入るコマンド | 102 個。`arch`、`coreutils`、`hostname`、`kill`、`uptime`、`chcon`、`runcon` は入らない | 107 個。`arch`、`hostname`、`kill`、`more`、`uptime` を含む。`chcon` と `runcon` はSELinux の追加の準備が要る |
| ライセンス | GPLv3 以降 | MIT |
| 実装言語 | C（gnulib を併用） | Rust |

## 動作の違い

| 場面 | GNU | uutils | 詳細 |
|---|---|---|---|
| 不正なオプションのエラー | 1 行と `Try '...--help'` | 複数行のメッセージ（`clap` が生成） | [「`--` / `-` / `--help`: 引数の読み方」](../common/args.md) |
| エラーメッセージの引用符 | UTF-8 ロケールで ‘…’ | '…' | 同上 |
| `POSIXLY_CORRECT` | オプションの読み方が変わる | 無視される | 同上 |
| `--help` と `--version` | 詳しい説明と著作権表示 | 簡素な出力 | [「共通の約束」](../common/README.md) |
| `ja_JP.UTF-8` での `sort`（本書の例の入力） | `C` と同じ並び | `en_US.UTF-8` と同じ並び | [「ロケールと照合順序」](../common/locale.md) |
| `sort --debug` の照合規則 | `C.UTF-8` | `und.UTF-8` | 同上 |
| `df -BM` の表示 | `64M` | `64` | [「`-h` / `--si` / `--block-size`: サイズの単位」](../common/units.md) |
| `BLOCK_SIZE=K df` の表示 | `65536K` | `65536` | 同上 |
| `ls -l --block-size=K` | `2930K` | `2930` | 同上 |
| `cp -RH link dest/`（`link` はディレクトリへのリンク） | ディレクトリとしてコピーする | `Is a directory` で失敗し、空のファイルを残す | [「`-H` / `-L` / `-P`: シンボリックリンクの扱い」](../common/symlinks.md) |
| `ls --color=always`（`TERM=dumb`） | 色を付けない | 色を付ける | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `ln` の失敗メッセージ | 先の名前を書かない | `'link' => 'orig'` と書く | [「`ln`: リンクを作る」](../files/ln.md) |
| `sha256sum -c` の警告 | 「読めなかった」が先 | 「一致しなかった」が先 | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |

## 同じになるもの

終了ステータス（`ls` の 2、`timeout` の 124、`expr` の 1 と 2 など）、`sort` のオプション（`-n`、`-h`、`-V`、`-k`）、`cut`、`paste`、`tr`、`wc`、`uniq`、`comm`、`join`、`date -d` の相対指定、ハッシュの値と `-c` の検証、`stat -c` の書式は、本書の例の範囲では同じ出力になった。`tr` が日本語を壊す挙動も同じである。

**同じになったことは、すべての入力で同じになることを意味しない。** 本書が試したのは、各コマンドの代表的な使い方だけである。スクリプトの移行では使っているオプションを一つずつ、自分の入力で試す。

## 参考

uutils のドキュメントは<https://uutils.org/coreutils/docs/> にある。互換性の最新の状況は GNU のテストをどれだけ通っているかを、同じドキュメントの `test_coverage` のページが示す。
