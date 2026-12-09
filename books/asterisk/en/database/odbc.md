# Connecting ODBC

The first step in using a database from Asterisk is to create an ODBC connection. Three configuration files are involved.

## Layout

| File | Contents |
|---|---|
| `/etc/odbcinst.ini` | The registration of the ODBC drivers (one per kind of database). The driver packages write it |
| `/etc/odbc.ini` | The definitions of the DSNs (Data Source Names): which driver connects to which database |
| `/etc/asterisk/res_odbc.conf` | The connections that Asterisk uses. It names the DSN |

## Checking the driver

```console
$ odbcinst -q -d
[SQLite]
[SQLite3]
```

The `SQLite3` driver is registered (the Debian package `libsqliteodbc` installed it). MariaDB and PostgreSQL each have their own driver packages (`odbc-mariadb`, `odbc-postgresql`, and so on).

## Creating the database and the DSN

Create a table of customers in an SQLite database for testing. Make the file writable by the `asterisk` user.

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE customers(number TEXT PRIMARY KEY, name TEXT); INSERT INTO customers VALUES ('5550123','Acme Trading'),('5550199','Example Inc.');"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

Write the DSN `asterisk` in `/etc/odbc.ini`.

```ini
; /etc/odbc.ini
[asterisk]
Description=Asterisk SQLite database
Driver=SQLite3
Database=/var/lib/asterisk/pbx.sqlite3
Timeout=2000
```

First check with the `isql` command that the connection works without going through Asterisk.

```console
$ bash -c "echo 'SELECT number, name FROM customers' | isql -b -d'|' asterisk"
5550123|Acme Trading
5550199|Example Inc.
```

If lines separated by `|` come back, the ODBC side works. Do not go on to the Asterisk configuration until this succeeds.

## Writing `res_odbc.conf`

```ini
; /etc/asterisk/res_odbc.conf
[asterisk]
enabled => yes
dsn => asterisk
pre-connect => yes
```

The name of the section (`asterisk`) is the name of the connection as used from the Asterisk side. In `dsn`, write the name of the DSN in `odbc.ini`. `pre-connect => yes` creates the connection at startup.

```console
$ asterisk -rx 'module reload res_odbc.so'
Module 'res_odbc.so' reloaded successfully.
$ asterisk -rx 'odbc show'

ODBC DSN Settings
-----------------

  Name:   asterisk
  DSN:    asterisk
    Number of active connections: 1 (out of 1)
    Cache Type: stack (last release, first re-use)
    Cache Usage: 1 cached out of 1
    Logging: Disabled
```

`Number of active connections: 1` shows that the connection was created. Write `username` and `password` in `res_odbc.conf` when the database has authentication, as MariaDB and PostgreSQL do.

## Things to watch out for

**Connections to the database are made in the middle of Asterisk's call processing.** If the database is slow or down, the processing of the call waits there too. Connection failures appear as warnings in the `full` log. Design the features that use a database so that the calls themselves (calls between extensions) can go on even if the database stops. For example, connect the call even if the lookup of the customer name fails.

SQLite is not suited to several processes writing to one file, and a production PBX uses a server-type database such as MariaDB or PostgreSQL. This book uses SQLite so that the verification fits in a single container.
