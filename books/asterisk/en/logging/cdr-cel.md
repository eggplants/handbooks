# CDR and CEL: call records

Who called whom last month, and for how many minutes? Billing and usage statistics need a record of each call.

## CDR: a summary of each call

A CDR is a one-line summary of one call. With the configuration that `make samples` installs, `cdr_csv` writes to `/var/log/asterisk/cdr-csv/Master.csv`. Make one call to check: alice calls bob at extension `200`.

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

`Set(CDR(userfield)=...)` writes a value to a CDR field. `CDR()` is the function that reads and writes the fields of the call record.

```console
$ cat /var/log/asterisk/cdr-csv/Master.csv
"","alice","200","internal",""""" <alice>","PJSIP/alice-00000000","PJSIP/bob-00000001","Dial","PJSIP/bob,10","2026-12-07 04:46:11","2026-12-07 04:46:13","2026-12-07 04:46:16",5,3,"ANSWERED","DOCUMENTATION","1796618771.0","sales-inquiry"
```

One line is one call. The columns come in the following order.

| Column | Contents | In this example |
|---|---|---|
| 1 | `accountcode` (an identifier for billing) | Empty |
| 2, 3 | `src` (the caller), `dst` (the extension called) | `alice`, `200` |
| 4 | `dcontext` (the dialplan context) | `internal` |
| 5 | `clid` (the caller ID as displayed) | `"" <alice>` |
| 6, 7 | `channel`, `dstchannel` (the channels of the two sides) | `PJSIP/alice-...`, `PJSIP/bob-...` |
| 8, 9 | `lastapp`, `lastdata` (the last application executed and its arguments) | `Dial`, `PJSIP/bob,10` |
| 10, 11, 12 | The times of the start (`start`), the answer (`answer`), and the end (`end`) | |
| 13, 14 | `duration` (seconds from the start of ringing to the hangup), `billsec` (seconds from the answer to the hangup) | `5`, `3` |
| 15 | `disposition` (the result) | `ANSWERED` |
| 16 | `amaflags` (the billing category) | `DOCUMENTATION` |
| 17 | `uniqueid` | |
| 18 | `userfield` (a free-form mark) | `sales-inquiry` |

**The times are written in UTC (Coordinated Universal Time).** A call made in the 11 o'clock hour, Japan time, was recorded in the 02 o'clock hour. The reason is that the sample has `usegmtime=yes` in `[csv]` of `cdr.conf`. To keep the times in Japan time, set it to `no`.

`disposition` is mainly one of four: `ANSWERED`, `NO ANSWER`, `BUSY`, and `FAILED`. With `congestion` in `cdr.conf` set to `yes`, congestion (`CONGESTION`) is also recorded separately from `FAILED`.

## Calls that were not answered

Do calls that were not answered remain in the CDR? Try two cases. One is calling carol, who is not registered (extension `201`), where the channel to the called party is never created at all. The other is ringing bob, who is registered, with nobody answering (extension `202`).

```console
$ awk -F, '{print $2, $3, $(NF-3)}' /var/log/asterisk/cdr-csv/Master.csv
"alice" "200" "ANSWERED"
"alice" "202" "NO ANSWER"
```

The output is the caller, the number called, and `disposition`, in that order (`PJSIP/bob,10` in `lastdata` contains a comma, so `awk` picks the field by counting from the end of the line). `202` (the call that rang bob and got no answer) was recorded as `NO ANSWER`. `201` (the call for which no channel to the called party was created) was not recorded. The option that records the latter is `unanswered` in `cdr.conf`, and its default is `no`. Set it to `yes` and call `201` again.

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

`201` was recorded as `FAILED`.

## `cdr_custom`: decide the fields and their order

To write only the fields you need, in the order you need, use `cdr_custom`. In `[mappings]` of `cdr_custom.conf`, write a file name and the values to write.

```ini
; /etc/asterisk/cdr_custom.conf
[mappings]
calls.csv => ${CSV_QUOTE(${CDR(src)})},${CSV_QUOTE(${CDR(dst)})},${CSV_QUOTE(${CDR(disposition)})},${CSV_QUOTE(${CDR(billsec)})},${CSV_QUOTE(${CDR(userfield)})}
```

`${CDR(field)}` is a CDR value, and `${CSV_QUOTE(...)}` puts a value in CSV form (enclosed in `"`). The file is created in `/var/log/asterisk/cdr-custom/`.

`cdr_custom` declines to load if Asterisk starts while its configuration file is empty. After writing the configuration, run `module load`.

```console
$ asterisk -rx 'module load cdr_custom.so'
Loaded cdr_custom.so
```

```console
$ cat /var/log/asterisk/cdr-custom/calls.csv
"alice","200","ANSWERED","3","sales-inquiry"
```

The call from alice to bob was recorded on one line, in the form that was written.

## CEL: the events in the course of a call

A CDR is a summary made after the call has ended. It does not keep when and where a call was transferred, or when it was put on hold. CEL records the events of channels as they happen. It is disabled by default.

In `cel.conf`, decide the events to record and where to write them.

```ini
; /etc/asterisk/cel.conf
[general]
enable=yes
apps=dial
events=CHAN_START,ANSWER,BRIDGE_ENTER,BRIDGE_EXIT,HANGUP,CHAN_END
```

`enable=yes` enables it, and `events` selects the events to record (`ALL` for all of them). `apps` selects the applications for which the `APP_START` and `APP_END` events are recorded.

**If you write `apps` but `events` has no `APP_START` and `APP_END`, loading the configuration fails.** The configuration above is such a case.

```console
$ asterisk -rx 'module reload cel'
The module 'cel' reported a reload failure
$ bash -c "grep ERROR /var/log/asterisk/messages.log | tail -n 1 | cut -c1-150"
[Dec  7 13:46:44] ERROR[63324] cel.c: Applications are listed to be tracked, but APP events are not tracked
$ asterisk -rx 'cel show status' | head -n 1
CEL Logging: Disabled
```

The reload failed, and CEL stays disabled. Add `APP_START` and `APP_END` to `events`.

```ini
; /etc/asterisk/cel.conf
[general]
enable=yes
apps=dial
events=APP_START,APP_END,CHAN_START,ANSWER,BRIDGE_ENTER,BRIDGE_EXIT,HANGUP,CHAN_END
```

The destination is decided by `cel_custom`, in `[mappings]` of `cel_custom.conf`. It is written in the same way as for `cdr_custom`.

```ini
; /etc/asterisk/cel_custom.conf
[mappings]
Master.csv => ${CSV_QUOTE(${eventtype})},${CSV_QUOTE(${CALLERID(num)})},${CSV_QUOTE(${CHANNEL(channame)})},${CSV_QUOTE(${CHANNEL(appname)})}
```

`${eventtype}` is the name of the event, and `CALLERID()` and `CHANNEL()` give the values of the channel of that event.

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

CEL is enabled, and the list shows the events recorded, the application tracked (`dial`), and the destinations (`CEL Custom CSV Logging`. The ODBC backend has no configuration, so it writes nothing). Make one call.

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

The events are listed in the order in which the call progressed. The channel of alice was created (`CHAN_START`), `Dial` started (`APP_START`), bob's channel was created, both sides answered (`ANSWER`), entered the bridge (`BRIDGE_ENTER`), and left it (`BRIDGE_EXIT`), `Dial` ended (`APP_END`), the call was hung up (`HANGUP`), and the channels disappeared (`CHAN_END`). For the events on bob's side, the caller ID column is `200` (the number that was called).

Where the CDR condensed this call into one line, CEL keeps the events of each channel as they happened. They are the material for reconstructing afterward the course of a call that spans several channels (transfers, conferences, queues).

Not run: `cel_odbc` (writing CEL to a database), `cel_manager` (output to AMI), and `CELGenUserEvent()` (an application that records events of your own).

## Things to watch out for

- CDR and CEL are records of calls, **not the content of calls.** Even so, the caller ID, the number called, and the times can be information about individuals. Decide how long to keep them and who can access them.
- If the destination of the CDR, a database or a file, stops working, records go missing. For important billing records, put a mechanism in place that detects failures of the destination.
