# 旧版からの移行

古い記事の設定例をそのまま書き写すと、動かないことがある。`sip.conf` に書いた電話機が見えない。`Macro()` が見つからない。`Monitor()` で、録音できない。Asterisk は、非推奨にしてから、何回かのリリースを経て、その機能を取り除くので、古いバージョンの資料は、いまのバージョンの説明とは限らない。

## 取り除かれた機能と代わりに使うもの

次の表は 21 と 23 の ChangeLog に書かれた、取り除かれた主な機能と、その代わりである。左の数字は取り除かれた系列を表す。

| 系列 | なくなったもの | 代わりに使うもの |
|---|---|---|
| 21 | `chan_sip`（`sip.conf`） | `chan_pjsip`（`pjsip.conf`）（[「電話機をつなぐ」](../pjsip/README.md)） |
| 21 | `Macro()`（`app_macro`） | `Gosub()`（[「`Gosub()`: サブルーチンを使う」](../dialplan-advanced/gosub.md)） |
| 21 | `Monitor()`（`res_monitor`） | `MixMonitor()` |
| 21 | `NoCDR()` | `CDR_PROP(disable)` |
| 21 | `SetAMAFlags()` | `CHANNEL(amaflags)` |
| 21 | `ImportVar()` | `IMPORT()` |
| 23 | `users.conf` | 各チャンネルドライバーの設定ファイル。`res_phoneprov` の設定は `phoneprov_users.conf` |
| 23 | `DeadAGI()` | `AGI()` |
| 23 | `QUEUE_MEMBER_COUNT()` | `QUEUE_MEMBER(キュー,logged)` |
| 23 | `VALID_EXTEN()` | `DIALPLAN_EXISTS()` |
| 23 | `musiconhold.conf` の `random`、`application=r` | `sort=random` |
| 23 | `voicemail.conf` の `maxmessage`、`minmessage` | `maxsecs`、`minsecs` |
| 23 | `logger.conf` の `rotatetimestamp` | `rotatestrategy` |
| 23 | CLI の `no debug channel` | `core set debug channel` |

21 では `chan_skinny`、`chan_mgcp`、`chan_alsa`、`app_osplookup` も取り除かれた。代わりになるものはない。`MeetMe()` は、24.0.0 のビルドに含まれない。会議室は `ConfBridge()` で作る（[「`ConfBridge()`: 会議室を作る」](../features/confbridge.md)）。21 では `app_meetme` から、SLA のアプリケーションが `app_sla` へ分けられた。

## 手元のビルドで確かめる

表の機能が 24.0.0 のビルドに、本当にないか、代わりのものがあるかを、実行して確かめる。

```console
$ bash -c 'for a in Macro MeetMe Monitor NoCDR DeadAGI SetAMAFlags ImportVar; do printf "%s: " $a; asterisk -rx "core show application $a" | head -n 1; done'
Macro: Your application(s) is (are) not registered
MeetMe: Your application(s) is (are) not registered
Monitor: Your application(s) is (are) not registered
NoCDR: Your application(s) is (are) not registered
DeadAGI: Your application(s) is (are) not registered
SetAMAFlags: Your application(s) is (are) not registered
ImportVar: Your application(s) is (are) not registered
$ bash -c 'for m in chan_sip app_macro res_monitor chan_skinny chan_mgcp chan_alsa; do printf "%s: " $m; asterisk -rx "module show like $m" | tail -n 1; done'
chan_sip: 0 modules loaded
app_macro: 0 modules loaded
res_monitor: 0 modules loaded
chan_skinny: 0 modules loaded
chan_mgcp: 0 modules loaded
chan_alsa: 0 modules loaded
```

アプリケーションは `not registered`（登録されていない）で、モジュールは `0 modules loaded` である。代わりのアプリケーションと関数は、どれも存在する。

```console
$ bash -c 'for a in Gosub Return ConfBridge MixMonitor AGI; do printf "%s: " $a; asterisk -rx "core show application $a" | grep -c "Info about"; done'
Gosub: 1
Return: 1
ConfBridge: 1
MixMonitor: 1
AGI: 1
$ bash -c 'for f in CDR_PROP IMPORT DIALPLAN_EXISTS QUEUE_MEMBER; do printf "%s: " $f; asterisk -rx "core show function $f" | grep -c "Info about"; done'
CDR_PROP: 1
IMPORT: 1
DIALPLAN_EXISTS: 1
QUEUE_MEMBER: 1
```

**古い資料の設定例はそのまま使わない。** 手元のバージョンで、`core show application アプリ名` か `core show function 関数名` を実行して、存在を確かめてから使う。

## `NoCDR()` の代わり: `CDR_PROP(disable)`

通話の記録を残したくない通話は、チャンネルの `CDR_PROP(disable)` に `1` を書く。通常の通話（`997`）と、記録を無効にした通話（`996`）を、一回ずつかけて比べる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 996,1,Set(CDR_PROP(disable)=1)
 same => n,Answer()
 same => n,Wait(1)
 same => n,Hangup()
exten => 997,1,Answer()
 same => n,Wait(1)
 same => n,Hangup()
```

```console
$ awk -F, '{print $2, $3, $(NF-3)}' /var/log/asterisk/cdr-csv/Master.csv
"alice" "997" "ANSWERED"
```

通話の記録には、`997` だけが残り、`996` は残らなかった。

## `sip.conf` を PJSIP の設定に変換する

`chan_sip` の `sip.conf` が手元にあるなら、ソースに付属する変換スクリプト（`contrib/scripts/sip_to_pjsip/sip_to_pjsip.py`）で、`pjsip.conf` の下書きを作れる。次の `sip.conf` を変換する。

```ini
[general]
context=default
udpbindaddr=0.0.0.0:5060
allowguest=no

[alice]
type=friend
host=dynamic
secret=alice-pass
context=internal
disallow=all
allow=ulaw
allow=alaw
qualify=yes
callerid="Alice" <100>
nat=force_rport,comedia
```

```console
$ cd /tmp/mig
$ python3 /usr/src/asterisk-24.0.0/contrib/scripts/sip_to_pjsip/sip_to_pjsip.py sip.conf pjsip.conf
Please, report any issue at:
    https://github.com/asterisk/asterisk/issues/
Reading sip.conf
Converting to PJSIP...
Writing pjsip.conf
$ cat pjsip.conf
;--
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
Non mapped elements start
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

[general]
udpbindaddr = 0.0.0.0:5060

[alice]
qualify = yes

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
Non mapped elements end
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
--;


[transport-udp]
type = transport
protocol = udp
bind = 0.0.0.0:5060

[alice]
type = aor
max_contacts = 1

[alice]
type = auth
username = alice
password = alice-pass

[alice]
type = endpoint
context = internal
disallow = all
allow = ulaw
allow = alaw
rtp_symmetric = yes
force_rport = yes
rewrite_contact = yes
callerid = "Alice" <100>
auth = alice
outbound_auth = alice
aors = alice
```

`type=friend` の一つの `[alice]` は `transport`、`aor`、`auth`、`endpoint` の、複数のセクションに分かれた（[「エンドポイント、AOR、認証: 内線を表す三つの設定」](../pjsip/objects.md)）。`nat=force_rport,comedia` は、`rtp_symmetric`、`force_rport`、`rewrite_contact` に対応づけられた。

**変換できなかった項目は出力の先頭の `Non mapped elements` に、そのまま残る。** この例では、`qualify=yes`（生死の確認）が変換されなかった。PJSIP では `aor` の `qualify_frequency` で、確認する間隔を、秒で決める（[「登録の確認」](../pjsip/registration.md)）。変換スクリプトの出力は下書きとして使い、`Non mapped elements` を一つずつ読んで、手で直す。

動かしていないもの: 変換した設定での、実際の電話機の登録と通話。
