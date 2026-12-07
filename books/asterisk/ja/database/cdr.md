# 通話記録とキューのログをデータベースに書く

通話の記録を、SQL で集計したい。誰が誰に、何時に、何秒話したか。ファイルのままでは扱いにくい。通話記録（CDR）とキューのログは、どちらもデータベースの表に書ける。

## CDR を表に書く: `cdr_adaptive_odbc`

`cdr_adaptive_odbc` は、CDR を、表の列に合わせて書く。表にない列は書かない。まず、表を作る。

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE cdr(calldate TEXT, clid TEXT, src TEXT, dst TEXT, dcontext TEXT, channel TEXT, dstchannel TEXT, lastapp TEXT, lastdata TEXT, duration INTEGER, billsec INTEGER, disposition TEXT, amaflags INTEGER, accountcode TEXT, uniqueid TEXT)"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

```ini
; /etc/asterisk/cdr_adaptive_odbc.conf
[acme]
connection=asterisk
table=cdr
alias start => calldate
```

`connection` は、`res_odbc.conf` の接続の名前、`table` は、書き込む表の名前である。CDR の項目の名前は `start` のように、表の列の名前（`calldate`）と違うものがあるので、`alias 項目名 => 列名` で結びつける。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,10)
 same => n,Hangup()
```

alice が bob に電話して、数秒話した。通話の記録が表に入っている。

```console
$ sqlite3 -header -column /var/lib/asterisk/pbx.sqlite3 'SELECT calldate, src, dst, channel, dstchannel, lastapp, duration, billsec, disposition FROM cdr'
calldate             src    dst  channel               dstchannel          lastapp  duration  billsec  disposition
-------------------  -----  ---  --------------------  ------------------  -------  --------  -------  -----------
2026-12-07 13:36:56  alice  200  PJSIP/alice-00000000  PJSIP/bob-00000001  Dial     5         3        ANSWERED
```

`duration` は、呼び出しを始めてから切れるまでの秒数、`billsec` は、応答してから切れるまでの秒数である。`disposition` は、結果（`ANSWERED`、`NO ANSWER`、`BUSY`、`FAILED`）を表す。集計には、SQL が使える。

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "SELECT src, COUNT(*) AS calls, SUM(billsec) AS seconds FROM cdr GROUP BY src"
alice|1|3
```

CDR の項目と、ファイルへの記録は、[「CDR と CEL: 通話の記録」](../logging/cdr-cel.md)で扱う。

## `queue_log` を表に書く

キューの `queue_log` も同じ接続で、表に書ける。`extconfig.conf` に、`queue_log` の表を指定する。

```ini
; /etc/asterisk/extconfig.conf
[settings]
queue_log => odbc,asterisk,queue_log
```

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE queue_log(id INTEGER PRIMARY KEY AUTOINCREMENT, time TEXT, callid TEXT, queuename TEXT, agent TEXT, event TEXT, data1 TEXT, data2 TEXT, data3 TEXT, data4 TEXT, data5 TEXT, serverid TEXT)"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

```ini
; /etc/asterisk/queues.conf
[support]
strategy=ringall
timeout=8
member => PJSIP/bob
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Queue(support,t,,,20)
 same => n,Hangup()
```

`extconfig.conf` の変更は再起動で反映される。

```console
$ sqlite3 -header -column /var/lib/asterisk/pbx.sqlite3 'SELECT time, queuename, agent, event, data1, data2, data3 FROM queue_log'
time                        queuename  agent      event           data1  data2         data3
--------------------------  ---------  ---------  --------------  -----  ------------  -----
2026-12-07 13:37:26.252423  NONE       NONE       QUEUESTART
2026-12-07 13:37:31.282782  support    NONE       ENTERQUEUE             alice         1
2026-12-07 13:37:33.377282  support    PJSIP/bob  CONNECT         2      1796618251.1  2
2026-12-07 13:37:36.463306  support    PJSIP/bob  COMPLETECALLER  2      3             1
$ cat /var/log/asterisk/queue_log
1796618189|NONE|NONE|NONE|QUEUESTART|
```

`ENTERQUEUE`、`CONNECT`、`COMPLETECALLER` が、表に入った。ファイル `queue_log` には、起動の記録（`QUEUESTART`）の一行だけがあり、通話の記録は書かれていない。データベースに書くとき、通話の記録はファイルには書かれない。**`time` 列には、マイクロ秒を含む時刻が入る。** MySQL と MariaDB で、`time` 列を `DATETIME` で作っていると、秒未満が捨てられるため、24.0.0 の Alembic の移行スクリプトは、これを `DATETIME(6)` に変えた（[「`queue_log`: キューの統計」](../queues/queue-log.md)）。SQLite の例は、列の型が文字列なので、そのまま入った。

ファイルにも書きたいときは、`logger.conf` の `[general]` に、`queue_log_to_file=yes` を書く（[「`logger.conf`: ログの出力先と種類」](../logging/logger.md)）。
