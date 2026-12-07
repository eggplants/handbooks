# ディレクトリとファイル: 設定と音声の置き場所

設定を直したいのに、どのファイルか分からない。録音を取り出したいのに、どこに保存されるのか分からない。Asterisk のファイルは、種類ごとにディレクトリが決まっている。

![設定、モジュール、音声と鍵、スプール、ログ、制御用ソケットの六つの置き場所](../images/directories.svg)

## 置き場所の一覧

| ディレクトリ | 置かれるもの |
|---|---|
| `/etc/asterisk` | 設定ファイル（`*.conf`） |
| `/usr/lib/asterisk/modules` | モジュール（`*.so`） |
| `/var/lib/asterisk` | 音声ファイル（`sounds`）、保留音（`moh`）、AGI のスクリプト（`agi-bin`）、AstDB（`astdb.sqlite3`）、鍵（`keys`）など |
| `/var/spool/asterisk` | 処理待ちや生成されたもの。ボイスメール（`voicemail`）、コールファイル（`outgoing`）、録音（`monitor`、`recording`） |
| `/var/log/asterisk` | ログ。`full`、`messages.log`、通話記録（`cdr-csv`、`cdr-custom`）、`queue_log` |
| `/var/run/asterisk` | 実行中だけ存在するファイル。CLI の接続先ソケット `asterisk.ctl` と `asterisk.pid` |

これは、ソースから `./configure` して `make install` した既定の配置である。ディストリビューションのパッケージは、別の場所に置くことがある。実際の置き場所は `/etc/asterisk/asterisk.conf` の `[directories]` が決め、サンプルでは次のようになっている。

```console
$ grep -E '^(ast[a-z]+dir) =>' /etc/asterisk/asterisk.conf
astcachedir => /var/cache/asterisk
astetcdir => /etc/asterisk
astmoddir => /usr/lib/asterisk/modules
astvarlibdir => /var/lib/asterisk
astdbdir => /var/lib/asterisk
astkeydir => /var/lib/asterisk
astdatadir => /var/lib/asterisk
astagidir => /var/lib/asterisk/agi-bin
astspooldir => /var/spool/asterisk
astrundir => /var/run/asterisk
astlogdir => /var/log/asterisk
astsbindir => /usr/sbin
```

サンプルの `asterisk.conf` はこれらを `[directories](!)` というテンプレートの形で書いている。`(!)` を付けたセクションは設定として読み込まれず、コンパイル時の既定値が使われる。置き場所を変えたいときは、この行を `[directories]` に書き換える。

## 実際の中身

```console
$ ls /var/lib/asterisk
agi-bin
astdb.sqlite3
documentation
firmware
images
keys
moh
phoneprov
rest-api
scripts
sounds
static-http
third-party
$ ls /var/spool/asterisk
dictate
meetme
monitor
outgoing
recording
system
tmp
voicemail
$ ls /var/log/asterisk
cdr-csv
cdr-custom
cel-custom
full
messages.log
queue_log
$ ls /var/run/asterisk
asterisk.ctl
asterisk.pid
```

`/var/lib/asterisk/sounds` の下には、言語ごとのディレクトリ（`en`、`ja`）が並ぶ。言語の切り替えは[「音声プロンプトの言語を切り替える」](../i18n/language.md)で扱う。

## `make samples` が置く設定ファイル

`make samples` は、`configs/samples/` にある 100 余りのサンプルを、`.sample` を外した名前で `/etc/asterisk` に置く。

```console
$ ls /etc/asterisk | wc -l
106
$ ls /etc/asterisk | head -n 12
acl.conf
adsi.conf
aeap.conf
agents.conf
alarmreceiver.conf
amd.conf
app_skel.conf
ari.conf
ast_debug_tools.conf
asterisk.adsi
asterisk.conf
calendar.conf
```

サンプルの中身は、ほとんどがコメントで、各項目の説明になっている。**`make samples` は、すでにある同名の設定ファイルを `.old` に改名してから上書きする。** 稼働中の PBX で実行すると、設定が初期状態に戻るので、使うのは新規に導入したときだけにする。実行したくない既存のファイルは、`make samples OVERWRITE=n` で飛ばせる（[「ソースからビルドする」](../install/build.md)で実際に確かめる）。

設定ファイルの一覧と、各ファイルの役割は付録の[「設定ファイルの一覧」](../appendix/config-files.md)にある。

## 設定ファイルの書き方

どの `*.conf` も INI に似た同じ書式である。

- `[名前]` でセクションを始める。セクションの中に `項目 = 値` を並べる。
- `;` から行末までがコメントである。
- `#include ファイル名` で、別のファイルを取り込める。

```ini
; /etc/asterisk/example.conf （書式の例）
[general]
setting = value ; 行末のコメント
#include "other.conf"
```
