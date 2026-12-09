# Realtime configuration

Rewriting `pjsip.conf` and reloading every time you add an extension is a chore. For registering extensions or changing settings from an outside system, it suits better to put the settings in database tables. The mechanism by which Asterisk reads a database instead of configuration files is called realtime configuration (Realtime).

## Reading the PJSIP configuration from a database

The PJSIP configuration goes through a framework called Sorcery, which lets you swap where the settings are read from. In `sorcery.conf` you write the source for each type of object, and in `extconfig.conf` you map the realtime tables to connections.

```ini
; /etc/asterisk/sorcery.conf
[res_pjsip]
endpoint=config,pjsip.conf,criteria=type=endpoint
endpoint=realtime,ps_endpoints
auth=config,pjsip.conf,criteria=type=auth
auth=realtime,ps_auths
aor=config,pjsip.conf,criteria=type=aor
aor=realtime,ps_aors
```

```ini
; /etc/asterisk/extconfig.conf
[settings]
ps_endpoints => odbc,asterisk
ps_auths => odbc,asterisk
ps_aors => odbc,asterisk
```

The line `endpoint=config,pjsip.conf,...` means that endpoints are read from the configuration file too, and the line `endpoint=realtime,ps_endpoints` means that they are then read from the `ps_endpoints` table in the database as well. `ps_endpoints => odbc,asterisk` in `extconfig.conf` says "the table `ps_endpoints` is read from the ODBC connection `asterisk`".

Create the tables and insert one extension, `dave`. The complete definitions of the tables that PJSIP uses are in `contrib/ast-db-manage` in the Asterisk source (Alembic migration scripts). Here the tables were created with only the minimum columns needed to make the example work.

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE ps_endpoints(id TEXT PRIMARY KEY, transport TEXT, aors TEXT, auth TEXT, context TEXT, disallow TEXT, allow TEXT, direct_media TEXT); CREATE TABLE ps_auths(id TEXT PRIMARY KEY, auth_type TEXT, username TEXT, password TEXT); CREATE TABLE ps_aors(id TEXT PRIMARY KEY, max_contacts INTEGER, qualify_frequency INTEGER, remove_existing TEXT);"
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "INSERT INTO ps_endpoints(id,aors,auth,context,disallow,allow) VALUES ('dave','dave','dave','internal','all','ulaw'); INSERT INTO ps_auths(id,auth_type,username,password) VALUES ('dave','userpass','dave','dave-pass'); INSERT INTO ps_aors(id,max_contacts) VALUES ('dave','1');"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

**Changes to `sorcery.conf` and `extconfig.conf` are not applied by `module reload`. They need a restart of Asterisk.** Restart, then check.

```console
$ asterisk -rx 'core show config mappings'
Config Engine: curl
Config Engine: sqlite3
Config Engine: odbc
===> ps_aors (db=asterisk, table=ps_aors)
===> ps_auths (db=asterisk, table=ps_auths)
===> ps_endpoints (db=asterisk, table=ps_endpoints)
$ bash -c "asterisk -rx 'pjsip show endpoints' | grep -E 'Endpoint:  dave'"
 Endpoint:  dave                                                 Unavailable   0 of inf
$ bash -c "asterisk -rx 'pjsip show endpoint dave' | grep -E '^ (context|aors|auth|allow) '"
 allow                              : (ulaw)
 aors                               : dave
 auth                               : dave
 context                            : internal
```

The `endpoint` named `dave` exists even though `pjsip.conf` has no `dave`. It was created from the database row. The `===>` lines of `core show config mappings` are the realtime mappings.

## Registration and changing settings

The phone of `dave` can register with the credentials in the database (`dave-pass`).

```console
$ bash -c "asterisk -rx 'pjsip show endpoints' | grep -A4 'Endpoint:  dave'"
 Endpoint:  dave                                                 Not in use    0 of inf
     InAuth:  dave/dave
        Aor:  dave                                               1
      Contact:  dave/sip:dave-0x5d1455ae4e00@192.168.50.33 d3a7126773 NonQual        -nan
```

Next, rewrite the row in the database. Do not reload.

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "UPDATE ps_endpoints SET context='other' WHERE id='dave'"
$ bash -c "asterisk -rx 'pjsip show endpoint dave' | grep -E '^ context'"
 context                            : other
```

`context` changed to `other`. Realtime settings are looked up in the database at the time they are used, so they take effect without waiting for a reload. Extensions can be added and changed from a web administration screen or from another system just by rewriting the database.

## What it suits and what it does not

**With realtime configuration, when the database stops, the authentication of extensions stops too.** Write the extensions that must work even when the database is down (reception, emergency contacts) in `pjsip.conf`. Even the dialplan can be written in realtime (`pbx_realtime`), but the official sample recommends reading with `func_odbc` for the dialplan. If you want to manage complex configuration in a database, make realtime only the parts that change often, like PJSIP.

Not run: storing registrations in the PJSIP `ps_contacts` table (in the examples of this book, registered locations are stored in AstDB), and the definitions of all the columns of the `ps_*` tables and their creation with Alembic.
