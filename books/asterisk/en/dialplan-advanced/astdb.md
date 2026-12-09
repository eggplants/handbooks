# AstDB: the built-in database

You want the state "this extension is forwarding its calls right now" to be remembered outside the dialplan. It is not a change worth rewriting a configuration file and reloading for. Asterisk has a small key-value database built in (AstDB), which survives restarts.

## Keys are "family/key"

An AstDB entry is a pair of a key of the form `family/key` and a string value. A family is a name that groups entries. For forwarding destinations, for example, you put a key for each extension in a family named `cfwd`.

From the dialplan, read and write with the `DB()` function, check for existence with `DB_EXISTS()`, and delete with `DB_DELETE()`.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 831,1,Set(DB(cfwd/100)=200)
 same => n,NoOp(read: ${DB(cfwd/100)} exists: ${DB_EXISTS(cfwd/100)} other key: ${DB_EXISTS(cfwd/999)})
 same => n,Set(DB_DELETE(cfwd/100)=)
 same => n,NoOp(after delete: ${DB_EXISTS(cfwd/100)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
read: 200 exists: 1 other key: 0
after delete: 0
```

`200` was put in `cfwd/100`, read back, checked for existence, and deleted. `DB_EXISTS()` returns 1 if the key exists and 0 if it does not.

## Operating it from the CLI

The `database` commands of the CLI read and write the same entries.

```console
$ asterisk -rx 'database put cfwd 100 200'
Updated database successfully
$ asterisk -rx 'database get cfwd 100'
Value: 200
$ asterisk -rx 'database show cfwd'
/cfwd/100                                         : 200
1 results found.
$ asterisk -rx 'database del cfwd 100'
Database entry removed.
```

`database show` lists the entries of the given family. Without arguments, it prints everything.

## Using it for call forwarding

AstDB suits state that changes often and should survive a power failure, such as the setting of a phone to "forward my calls to another extension". In the next example, when a call arrives for extension `100`, it is sent to the forwarding destination if `cfwd/100` holds one.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,GotoIf(${DB_EXISTS(cfwd/100)}?forward)
 same => n,Dial(PJSIP/alice,20)
 same => n,Hangup()
 same => n(forward),NoOp(forward to ${DB(cfwd/100)})
 same => n,Dial(PJSIP/${DB(cfwd/100)},20)
 same => n,Hangup()
```

A number that takes a forwarding destination entered on a phone and writes it to AstDB (for example, dialing `*72` followed by the destination) can be built by combining `Set(DB(...)=...)` with `${EXTEN:3}`, which takes part of the number.

## Where it is stored

AstDB is stored in an SQLite3 file (`/var/lib/asterisk/astdb.sqlite3`). It survives stopping and restarting Asterisk.

```console
$ ls -l /var/lib/asterisk/astdb.sqlite3
-rw-r--r-- 1 asterisk asterisk 12288 Dec  7 13:21 /var/lib/asterisk/astdb.sqlite3
$ sqlite3 /var/lib/asterisk/astdb.sqlite3 '.schema astdb'
CREATE TABLE astdb(key TEXT, value TEXT, PRIMARY KEY(key));
```

The table has only two columns, `key` and `value`. `key` holds keys with a leading `/`, such as `/cfwd/100`.

**Values put in AstDB stay forever, separately from call records and call data.** If you do not delete the entries you are done with, they keep accumulating. For example, delete an entry created for a call with `DB_DELETE()` when the call ends. For large amounts of data, or data shared among several PBXs, use an external database, not AstDB ([Database integration](../database/README.md)).
