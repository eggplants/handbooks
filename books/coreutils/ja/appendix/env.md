# 環境変数

GNU coreutils 9.12 のドキュメント（`doc/coreutils.texi`）が挙げる環境変数のうち、本書で動作を確かめたものを中心にまとめる。

| 変数 | 内容 | 関連するページ |
|---|---|---|
| `LC_ALL`、`LC_COLLATE`、`LC_CTYPE`、`LANG` | ロケール。並べ替え、文字の扱いを決める。`LC_ALL` が最優先 | [「ロケールと照合順序」](../common/locale.md) |
| `TZ` | タイムゾーン。`date`、`ls -l`、`stat` の表示に影響する | [「`date`: 日付と時刻を扱う」](../script/date.md) |
| `POSIXLY_CORRECT` | POSIX に厳密に従う。オプションの読み方、`df` と `du` の単位が変わる | [「`--` / `-` / `--help`: 引数の読み方」](../common/args.md) |
| `_POSIX2_VERSION` | 準拠する POSIX のバージョンを指定する | ドキュメントの「Standards conformance」 |
| `BLOCK_SIZE`、`BLOCKSIZE` | サイズ表示の単位の既定 | [「`-h` / `--si` / `--block-size`: サイズの単位」](../common/units.md) |
| `DF_BLOCK_SIZE`、`DU_BLOCK_SIZE`、`LS_BLOCK_SIZE` | `df`、`du`、`ls` のサイズ表示の単位の既定 | 同上 |
| `LS_COLORS` | `ls --color` の配色。`dircolors` が既定値を作る | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `TIME_STYLE` | `ls -l` の時刻の書式の既定 | 同上 |
| `QUOTING_STYLE` | `ls` が名前を引用符で囲む方式の既定 | 同上 |
| `TMPDIR` | `mktemp -t` や `sort` が一時ファイルを置く場所 | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `OMP_NUM_THREADS`、`OMP_THREAD_LIMIT` | `nproc` が返す値に影響する | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `VERSION_CONTROL`、`SIMPLE_BACKUP_SUFFIX` | `cp -b` などが作るバックアップの方式と接尾辞 | [「`cp` / `mv` / `rm`: コピーする、移す、消す」](../files/cp-mv-rm.md) |
| `COLUMNS`、`TABSIZE` | `ls` の列の幅と、タブの幅 | |
| `TERM`、`COLORTERM` | `ls --color` が色を付けるかの判定 | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `PATH` | 実行ファイルを探す場所。複数の実装が入っているときの順序を決める | [「coreutils の導入」](../intro/install.md) |
