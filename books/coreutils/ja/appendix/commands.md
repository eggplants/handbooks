# コマンド索引

GNU coreutils 9.12 の `README` が挙げるプログラムを、名前順に並べる。`coreutils`（単一のバイナリ）は既定では作られないので除いた。「本書の記述」の欄はそのコマンドを扱ったページである。

| コマンド | 内容 | 本書の記述 |
|---|---|---|
| `[` | `test` の別名 | [「`test` / `expr`: 条件を判定する、計算する」](../script/test-expr.md) |
| `arch` | マシンのアーキテクチャを出す（`uname -m` と同じ） | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `b2sum` | BLAKE2 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `base32` | Base32 で符号化する | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `base64` | Base64 で符号化する | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `basename` | パスの最後の要素を取り出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `basenc` | 複数の方式で符号化する | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `cat` | ファイルをつなげて出す | [「`cat` / `tac` / `nl`: 全体を出す」](../view/cat.md) |
| `chcon` | SELinux のセキュリティコンテキストを変える | 扱わない |
| `chgrp` | グループを変える | [「`chmod` / `chown` / `chgrp`: 権限と所有者を変える」](../attrs/chmod-chown.md) |
| `chmod` | 権限を変える | [「`chmod` / `chown` / `chgrp`: 権限と所有者を変える」](../attrs/chmod-chown.md) |
| `chown` | 所有者を変える | [「`chmod` / `chown` / `chgrp`: 権限と所有者を変える」](../attrs/chmod-chown.md) |
| `chroot` | ルートディレクトリを変えて実行する | 扱わない |
| `cksum` | チェックサム（CRC など）を出す | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `comm` | 二つの並べ替え済みファイルを比べる | [「`uniq` / `comm` / `join`: 重複と突き合わせ」](../order/uniq-comm.md) |
| `cp` | コピーする | [「`cp` / `mv` / `rm`: コピーする、移す、消す」](../files/cp-mv-rm.md) |
| `csplit` | 内容で分割する | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `cut` | 列を切り出す | [「`cut` / `paste` / `tr`: 列と文字を扱う」](../shape/cut-paste-tr.md) |
| `date` | 日時を出す・設定する | [「`date`: 日付と時刻を扱う」](../script/date.md) |
| `dd` | ブロック単位でコピー・変換する | 扱わない |
| `df` | ファイルシステムの空きを出す | [「`df` / `du`: ディスクの空きと使用量」](../system/df-du.md) |
| `dir` | `ls -C -b` と同じ | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `dircolors` | `LS_COLORS` を作る | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `dirname` | パスのディレクトリ部分を取り出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `du` | ディスク使用量を出す | [「`df` / `du`: ディスクの空きと使用量」](../system/df-du.md) |
| `echo` | 引数を出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `env` | 環境を変えて実行する | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `expand` | タブを空白にする | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `expr` | 式を評価する | [「`test` / `expr`: 条件を判定する、計算する」](../script/test-expr.md) |
| `factor` | 素因数分解する | 扱わない |
| `false` | 常に失敗する | [「`test` / `expr`: 条件を判定する、計算する」](../script/test-expr.md) |
| `fmt` | 段落を整形する | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `fold` | 行を折り返す | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `groups` | 所属グループを出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `head` | 先頭を出す | [「`head` / `tail`: 先頭と末尾を出す」](../view/head-tail.md) |
| `hostid` | ホストの数値 ID を出す | 扱わない |
| `hostname` | ホスト名を出す・設定する | 扱わない |
| `id` | ユーザーとグループの ID を出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `install` | 権限を設定してコピーする | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `join` | キーで二つのファイルを結合する | [「`uniq` / `comm` / `join`: 重複と突き合わせ」](../order/uniq-comm.md) |
| `kill` | シグナルを送る | 扱わない |
| `link` | `ln` の素朴版（ハードリンクを作る） | 扱わない |
| `ln` | リンクを作る | [「`ln`: リンクを作る」](../files/ln.md) |
| `logname` | ログイン名を出す | 扱わない |
| `ls` | 一覧を出す | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `md5sum` | MD5 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `mkdir` | ディレクトリを作る | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `mkfifo` | 名前付きパイプを作る | 扱わない |
| `mknod` | 特殊ファイルを作る | 扱わない |
| `mktemp` | 一時ファイルを作る | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `mv` | 移す・名前を変える | [「`cp` / `mv` / `rm`: コピーする、移す、消す」](../files/cp-mv-rm.md) |
| `nice` | 優先度を変えて実行する | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `nl` | 行番号を付ける | [「`cat` / `tac` / `nl`: 全体を出す」](../view/cat.md) |
| `nohup` | ハングアップを無視して実行する | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `nproc` | 使える CPU の数を出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `numfmt` | 数を単位付きに変換する | [「`-h` / `--si` / `--block-size`: サイズの単位」](../common/units.md) |
| `od` | バイト列を表示する | [「`wc` / `od`: 数える、バイト列を読む」](../view/wc-od.md) |
| `paste` | ファイルを列として貼り合わせる | [「`cut` / `paste` / `tr`: 列と文字を扱う」](../shape/cut-paste-tr.md) |
| `pathchk` | パスの妥当性・移植性を調べる | 扱わない |
| `pinky` | `who` の軽量版 | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `pr` | 印刷用に整形する | 扱わない |
| `printenv` | 環境変数を出す | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `printf` | 書式を指定して出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `ptx` | 置換索引を作る | 扱わない |
| `pwd` | カレントディレクトリを出す | 扱わない |
| `readlink` | リンクの先を出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `realpath` | 正規化した絶対パスを出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `rm` | 消す | [「`cp` / `mv` / `rm`: コピーする、移す、消す」](../files/cp-mv-rm.md) |
| `rmdir` | 空のディレクトリを消す | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `runcon` | セキュリティコンテキストを指定して実行する | 扱わない |
| `seq` | 数列を出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `sha1sum` | SHA-1 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `sha224sum` | SHA-224 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `sha256sum` | SHA-256 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `sha384sum` | SHA-384 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `sha512sum` | SHA-512 のハッシュ | [「`sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化」](../hash/checksum-base64.md) |
| `shred` | 上書きして消す | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `shuf` | ランダムに並べる | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `sleep` | 待つ | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `sort` | 並べ替える | [「`sort`: 行を並べ替える」](../order/sort.md) |
| `split` | 分割する | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `stat` | 属性を詳しく出す | [「`stat` / `touch`: 詳しく調べる、時刻を変える」](../attrs/stat-touch.md) |
| `stdbuf` | 入出力のバッファを変えて実行する | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `stty` | 端末の設定を出す・変える | 扱わない |
| `sum` | 古い形式のチェックサム | 扱わない |
| `sync` | 書き込みをディスクに反映する | 扱わない |
| `tac` | 行を逆順に出す | [「`cat` / `tac` / `nl`: 全体を出す」](../view/cat.md) |
| `tail` | 末尾を出す | [「`head` / `tail`: 先頭と末尾を出す」](../view/head-tail.md) |
| `tee` | 標準入力をファイルと標準出力へ出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
| `test` | 条件を判定する | [「`test` / `expr`: 条件を判定する、計算する」](../script/test-expr.md) |
| `timeout` | 時間を制限して実行する | [「`timeout` / `sleep` / `env` / `nice` / `nohup` / `stdbuf`: 実行を制御する」](../script/timeout-env.md) |
| `touch` | 時刻を変える・ファイルを作る | [「`stat` / `touch`: 詳しく調べる、時刻を変える」](../attrs/stat-touch.md) |
| `tr` | 文字を置き換える | [「`cut` / `paste` / `tr`: 列と文字を扱う」](../shape/cut-paste-tr.md) |
| `true` | 常に成功する | [「`test` / `expr`: 条件を判定する、計算する」](../script/test-expr.md) |
| `truncate` | 大きさを変える | [「`mkdir` / `mktemp` / `install` / `truncate` / `shred`: 作る、一時的に作る、切り詰める、消去する」](../files/mkdir-mktemp.md) |
| `tsort` | トポロジカルソートする | 扱わない |
| `tty` | 端末の名前を出す | 扱わない |
| `uname` | OS とマシンの情報を出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `unexpand` | 空白をタブにする | [「`fold` / `fmt` / `split` / `csplit`: 折り返す、分ける」](../shape/fold-split.md) |
| `uniq` | 隣り合う重複をまとめる | [「`uniq` / `comm` / `join`: 重複と突き合わせ」](../order/uniq-comm.md) |
| `unlink` | `rm` の素朴版（1 つのファイルを消す） | 扱わない |
| `uptime` | 稼働時間を出す | 扱わない |
| `users` | ログイン中のユーザー名を出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `vdir` | `ls -l -b` と同じ | [「`ls`: 一覧を表示する」](../attrs/ls.md) |
| `wc` | 行・語・バイトを数える | [「`wc` / `od`: 数える、バイト列を読む」](../view/wc-od.md) |
| `who` | ログイン中のユーザーを出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `whoami` | 有効なユーザー名を出す | [「`id` / `uname` / `nproc` / `who`: ユーザーとマシンの情報」](../system/id-uname.md) |
| `yes` | 同じ文字列を繰り返し出す | [「`printf` / `echo` / `seq` / `shuf`: 出力を作る」](../script/printf-seq.md) |
