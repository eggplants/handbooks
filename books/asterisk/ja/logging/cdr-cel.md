# CDR と CEL: 通話の記録

先月、誰が誰に、何分間、電話をかけたか。請求や、利用状況の集計には、通話ごとの記録が要る。

## CDR: 通話ごとの要約

CDR は一つの通話について、一行の要約を残す。`make samples` で入る設定のままで、`cdr_csv` が、`/var/log/asterisk/cdr-csv/Master.csv` に書く。通話を一つ作って、確かめる。alice が内線 `200` で bob に電話する。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Set(CDR(userfield)=sales-inquiry)
 same => n,Dial(PJSIP/bob,10)
 same => n,Hangup()
exten => 201,1,Dial(PJSIP/carol,5)
 same => n,Hangup()
exten => 202,1,Dial(PJSIP/bob,3)
 same => n,Hangup()
```

`Set(CDR(userfield)=...)` は、CDR の項目に、値を書き込む。`CDR()` は、通話の記録の項目を読み書きする関数である。

```console
$ cat /var/log/asterisk/cdr-csv/Master.csv
"","alice","200","internal",""""" <alice>","PJSIP/alice-00000000","PJSIP/bob-00000001","Dial","PJSIP/bob,10","2026-12-07 04:46:11","2026-12-07 04:46:13","2026-12-07 04:46:16",5,3,"ANSWERED","DOCUMENTATION","1796618771.0","sales-inquiry"
```

一行が一つの通話である。列は次の順に並ぶ。

| 列 | 内容 | この例 |
|---|---|---|
| 1 | `accountcode`（課金のための識別子） | 空 |
| 2、3 | `src`（発信元）、`dst`（かけた先の内線） | `alice`、`200` |
| 4 | `dcontext`（ダイヤルプランのコンテキスト） | `internal` |
| 5 | `clid`（発信者番号の表示） | `"" <alice>` |
| 6、7 | `channel`、`dstchannel`（双方のチャンネル） | `PJSIP/alice-...`、`PJSIP/bob-...` |
| 8、9 | `lastapp`、`lastdata`（最後に実行したアプリケーションと引数） | `Dial`、`PJSIP/bob,10` |
| 10、11、12 | 発信（`start`）、応答（`answer`）、終了（`end`）の時刻 | |
| 13、14 | `duration`（呼び出しから切れるまでの秒数）、`billsec`（応答してから切れるまでの秒数） | `5`、`3` |
| 15 | `disposition`（結果） | `ANSWERED` |
| 16 | `amaflags`（課金の分類） | `DOCUMENTATION` |
| 17 | `uniqueid` | |
| 18 | `userfield`（自由な印） | `sales-inquiry` |

**時刻は UTC（協定世界時）で書かれている。** 日本時間の 11 時台の通話が 02 時台と記録された。`cdr.conf` の `[csv]` の `usegmtime=yes` がサンプルの設定だからである。日本時間で残したいときは、`no` にする。

`disposition` は、`ANSWERED`（応答）、`NO ANSWER`（応答なし）、`BUSY`（話し中）、`FAILED`（失敗）の四つが主である。`cdr.conf` の `congestion` を `yes` にすると、輻輳（`CONGESTION`）も、`FAILED` と分けて記録される。

## 応答しなかった通話

応答のなかった通話は CDR に残るか。二つの場合を試す。一つは、登録のない carol に電話する場合（内線 `201`）で、呼び出す先のチャンネルが、そもそも作られない。もう一つは、登録済みの bob を呼び出して、誰も出ない場合（内線 `202`）である。

```console
$ awk -F, '{print $2, $3, $(NF-3)}' /var/log/asterisk/cdr-csv/Master.csv
"alice" "200" "ANSWERED"
"alice" "202" "NO ANSWER"
```

出力は発信元、かけた先、`disposition` の順である（`lastdata` の `PJSIP/bob,10` が、コンマを含むので、`awk` で、行の末尾から数えて取り出した）。`202`（bob を呼び出して、応答がなかった通話）は、`NO ANSWER` で記録された。`201`（呼び出す先のチャンネルが作られなかった通話）は、記録されていない。後者を記録するのが、`cdr.conf` の `unanswered` で、既定は `no` である。`yes` にして、`201` をもう一度かける。

```console
$ sed -i 's/^;unanswered *= *no/unanswered=yes/' /etc/asterisk/cdr.conf
$ asterisk -rx 'module reload cdr'
Module 'cdr' reloaded successfully.
```

```console
$ awk -F, '{print $2, $3, $(NF-3)}' /var/log/asterisk/cdr-csv/Master.csv
"alice" "200" "ANSWERED"
"alice" "202" "NO ANSWER"
"alice" "201" "FAILED"
```

`201` が、`FAILED` で記録された。

## `cdr_custom`: 項目と順序を決める

必要な項目だけを、必要な順序で書き出したいなら、`cdr_custom` を使う。`cdr_custom.conf` の `[mappings]` に、ファイル名と、書き出す値を書く。

```ini
; /etc/asterisk/cdr_custom.conf
[mappings]
calls.csv => ${CSV_QUOTE(${CDR(src)})},${CSV_QUOTE(${CDR(dst)})},${CSV_QUOTE(${CDR(disposition)})},${CSV_QUOTE(${CDR(billsec)})},${CSV_QUOTE(${CDR(userfield)})}
```

`${CDR(項目)}` が、CDR の値で、`${CSV_QUOTE(...)}` は、値を CSV の形（`"` で囲む）にする。ファイルは `/var/log/asterisk/cdr-custom/` に作られる。

`cdr_custom` は、設定ファイルが空のまま起動すると、読み込みを断る。設定を書いたあとで、`module load` する。

```console
$ asterisk -rx 'module load cdr_custom.so'
Loaded cdr_custom.so
```

```console
$ cat /var/log/asterisk/cdr-custom/calls.csv
"alice","200","ANSWERED","3","sales-inquiry"
```

alice から bob への通話が書いた形で、一行で記録された。

## CEL: 通話の途中の出来事

CDR は通話が終わってからの要約である。通話がいつ、どこへ転送されたのか、いつ保留になったのかは残らない。CEL はチャンネルの出来事を、その都度残す。既定では無効である。

`cel.conf` に、記録する出来事と、書き出し先を決める。

```ini
; /etc/asterisk/cel.conf
[general]
enable=yes
apps=dial
events=CHAN_START,ANSWER,BRIDGE_ENTER,BRIDGE_EXIT,HANGUP,CHAN_END
```

`enable=yes` で有効にし、`events` で、記録する出来事を選ぶ（`ALL` で全部）。`apps` は、`APP_START` と `APP_END` の出来事を、記録するアプリケーションを選ぶ。

**`apps` を書いたのに、`events` に `APP_START` と `APP_END` がないと、設定の読み込みに失敗する。** 上の設定がそれである。

```console
$ asterisk -rx 'module reload cel'
The module 'cel' reported a reload failure
$ bash -c "grep ERROR /var/log/asterisk/messages.log | tail -n 1 | cut -c1-150"
[Dec  7 13:46:44] ERROR[63324] cel.c: Applications are listed to be tracked, but APP events are not tracked
$ asterisk -rx 'cel show status' | head -n 1
CEL Logging: Disabled
```

失敗したまま、CEL は無効のままである。`events` に、`APP_START` と `APP_END` を足す。

```ini
; /etc/asterisk/cel.conf
[general]
enable=yes
apps=dial
events=APP_START,APP_END,CHAN_START,ANSWER,BRIDGE_ENTER,BRIDGE_EXIT,HANGUP,CHAN_END
```

書き出し先は、`cel_custom` が、`cel_custom.conf` の `[mappings]` で決める。`cdr_custom` と同じ書き方である。

```ini
; /etc/asterisk/cel_custom.conf
[mappings]
Master.csv => ${CSV_QUOTE(${eventtype})},${CSV_QUOTE(${CALLERID(num)})},${CSV_QUOTE(${CHANNEL(channame)})},${CSV_QUOTE(${CHANNEL(appname)})}
```

`${eventtype}` は、出来事の名前で、`CALLERID()` と `CHANNEL()` は、その出来事の、チャンネルの値である。

```console
$ asterisk -rx 'module load cel_custom.so'
Loaded cel_custom.so
$ asterisk -rx 'module reload cel'
Module 'cel' reloaded successfully.
$ asterisk -rx 'cel show status'
CEL Logging: Enabled
CEL Tracking Event: CHAN_START
CEL Tracking Event: CHAN_END
CEL Tracking Event: HANGUP
CEL Tracking Event: ANSWER
CEL Tracking Event: APP_START
CEL Tracking Event: APP_END
CEL Tracking Event: BRIDGE_ENTER
CEL Tracking Event: BRIDGE_EXIT
CEL Tracking Application: dial
CEL Event Subscriber: CEL Custom CSV Logging
CEL Event Subscriber: ODBC CEL backend
```

CEL が有効になり、記録する出来事、追跡するアプリケーション（`dial`）、書き出し先（`CEL Custom CSV Logging`。ODBC のバックエンドは、設定がないので、何も書かない）が並んだ。通話を一つ作る。

```console
$ cat /var/log/asterisk/cel-custom/Master.csv
"CHAN_START","alice","PJSIP/alice-00000008",""
"APP_START","alice","PJSIP/alice-00000008","Dial"
"CHAN_START","","PJSIP/bob-00000009",""
"ANSWER","200","PJSIP/bob-00000009","AppDial"
"ANSWER","alice","PJSIP/alice-00000008","Dial"
"BRIDGE_ENTER","200","PJSIP/bob-00000009","AppDial"
"BRIDGE_ENTER","alice","PJSIP/alice-00000008","Dial"
"BRIDGE_EXIT","alice","PJSIP/alice-00000008","Dial"
"BRIDGE_EXIT","200","PJSIP/bob-00000009","AppDial"
"APP_END","alice","PJSIP/alice-00000008","Dial"
"HANGUP","alice","PJSIP/alice-00000008",""
"CHAN_END","alice","PJSIP/alice-00000008",""
"HANGUP","200","PJSIP/bob-00000009","AppDial"
"CHAN_END","200","PJSIP/bob-00000009","AppDial"
```

出来事が通話の進行の順に並ぶ。alice のチャンネルができ（`CHAN_START`）、`Dial` が始まり（`APP_START`）、bob のチャンネルができ、双方が応答して（`ANSWER`）、ブリッジに入り（`BRIDGE_ENTER`）、出て（`BRIDGE_EXIT`）、`Dial` が終わり（`APP_END`）、切れて（`HANGUP`）、チャンネルが消えた（`CHAN_END`）。bob の側の出来事は、発信者番号の列が `200`（かけられた先の番号）になる。

CDR がこの通話を一行にまとめたのに対し、CEL はチャンネルごとの出来事を、そのまま残す。複数のチャンネルをまたぐ通話（転送、会議、キュー）の経過を、あとから再構築するときの材料になる。

動かしていないもの: `cel_odbc`（CEL のデータベースへの書き出し）、`cel_manager`（AMI への出力）、`CELGenUserEvent()`（独自の出来事を記録するアプリケーション）。

## 気をつけること

- CDR と CEL は通話の記録であって、**通話の内容ではない。** ただし、発信者番号、かけた先、時刻は、個人に関する情報になりうる。保存する期間と、アクセスできる人を決めておく。
- CDR の書き出し先がデータベースやファイルであれば、止まると、記録が欠ける。重要な課金の記録には書き出し先の障害を検知する仕組みを置く。
