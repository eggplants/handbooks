# `queue_log`: queue statistics

"How many support calls came in last week, and how many of them were answered?" A queue writes the events of its calls to `queue_log`. Aggregating them gives the answer rate and the waiting times.

## The record of one call

The following records alice calling the queue of bob and carol, carol answering, and the call ending.

```console
$ cat /var/log/asterisk/queue_log
1796617797|1796617797.0|support|NONE|ENTERQUEUE||alice|1
1796617800|1796617797.0|support|PJSIP/carol|CONNECT|3|1796617797.1|3
1796617803|1796617797.0|support|PJSIP/carol|COMPLETECALLER|3|3|1
```

Each line is one event and consists of fields separated by `|`.

| Field | Contents |
|---|---|
| 1 | The time the event occurred (UNIX time) |
| 2 | The identifier of the call (`Uniqueid`) |
| 3 | The name of the queue |
| 4 | The member (`NONE` for an event that involves no member) |
| 5 | The name of the event |
| 6 onward | Additional information that depends on the event |

This call produced three lines.

- `ENTERQUEUE`: the caller (`alice`) entered the queue. The `1` at the end is the position in the queue.
- `CONNECT`: the call was connected to a member (`carol`). Field 6 is the number of seconds waited, and field 8 is the number of seconds the member's phone rang.
- `COMPLETECALLER`: the caller hung up first, and the call ended. Field 6 is the number of seconds waited, field 7 the number of seconds talked, and field 8 the position in the queue on entering. When the member hangs up first, the event is `COMPLETEAGENT`.

## Event names

| Event | Meaning |
|---|---|
| `ENTERQUEUE` | The caller entered the queue |
| `CONNECT` | The call was connected to a member |
| `COMPLETECALLER`, `COMPLETEAGENT` | The call ended (the name depends on which side hung up) |
| `ABANDON` | The caller gave up and hung up before being connected |
| `RINGNOANSWER` | A member was rung but did not answer |
| `EXITWITHTIMEOUT` | The caller left the queue after the maximum waiting time passed |
| `PAUSE`, `UNPAUSE` | A member paused or unpaused |
| `ADDMEMBER`, `REMOVEMEMBER` | A member was added to or removed from the queue |

## An example of aggregation

Count the calls that each member took with `awk`.

```console
$ bash -c "awk -F'|' '\$5==\"CONNECT\"{n[\$4]++} END{for(a in n) print a, n[a]}' /var/log/asterisk/queue_log"
PJSIP/carol 1
```

## Where it is stored

By default it is written to the file `/var/log/asterisk/queue_log`. In large operations, have it written to a database and use SQL for the aggregation ([Writing call records and the queue log to a database](../database/cdr.md)). Log rotation is done with the `queue_log` setting in `logger.conf` ([`logger.conf`: log destinations and levels](../logging/logger.md)).

With the 24.0.0 update, the `time` column of `queue_log`, when written to a MySQL or MariaDB database, changed from `DATETIME` to `DATETIME(6)`. Asterisk writes times with microsecond precision, but the previous column stored them only to the second. This change runs an ALTER that rebuilds the table, and on a large table, writes are held up while it runs. PostgreSQL is not affected (source: the ChangeLog of 24.0.0).
