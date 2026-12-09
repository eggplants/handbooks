# Writing call records and the queue log to a database

You want to aggregate call records with SQL: who talked to whom, at what time, for how many seconds. As files they are hard to work with. Both call detail records (CDR) and the queue log can be written to database tables.

## Writing CDRs to a table: `cdr_adaptive_odbc`

`cdr_adaptive_odbc` writes CDRs to fit the columns of the table. It does not write the columns that the table lacks. First, create the table.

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

`connection` is the name of the connection in `res_odbc.conf`, and `table` is the name of the table to write to. Some CDR field names, such as `start`, differ from the column names of the table (`calldate`), so tie them together with `alias field => column`.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,10)
 same => n,Hangup()
```

Here alice called bob and talked for a few seconds. The record of the call is in the table.

```console
$ sqlite3 -header -column /var/lib/asterisk/pbx.sqlite3 'SELECT calldate, src, dst, channel, dstchannel, lastapp, duration, billsec, disposition FROM cdr'
calldate             src    dst  channel               dstchannel          lastapp  duration  billsec  disposition
-------------------  -----  ---  --------------------  ------------------  -------  --------  -------  -----------
2026-12-07 13:36:56  alice  200  PJSIP/alice-00000000  PJSIP/bob-00000001  Dial     5         3        ANSWERED
```

`duration` is the number of seconds from the start of the call to the hangup, and `billsec` is the number of seconds from the answer to the hangup. `disposition` shows the result (`ANSWERED`, `NO ANSWER`, `BUSY`, `FAILED`). You can aggregate with SQL.

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "SELECT src, COUNT(*) AS calls, SUM(billsec) AS seconds FROM cdr GROUP BY src"
alice|1|3
```

The CDR fields and recording to files are covered in [CDR and CEL: call records](../logging/cdr-cel.md).

## Writing `queue_log` to a table

The `queue_log` of the queues can be written to a table over the same connection. Specify the table for `queue_log` in `extconfig.conf`.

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

The change to `extconfig.conf` takes effect with a restart.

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

`ENTERQUEUE`, `CONNECT`, and `COMPLETECALLER` went into the table. The file `queue_log` has only the one line that records the startup (`QUEUESTART`), and no call records were written to it. When the log is written to a database, call records are not written to the file. **The `time` column receives times that include microseconds.** With MySQL and MariaDB, a `time` column created as `DATETIME` discards the fraction below a second, so the Alembic migration script of 24.0.0 changed it to `DATETIME(6)` ([`queue_log`: queue statistics](../queues/queue-log.md)). In the SQLite example the column type is text, so the values went in unchanged.

To write to the file as well, write `queue_log_to_file=yes` in `[general]` of `logger.conf` ([`logger.conf`: log destinations and levels](../logging/logger.md)).
