# `func_odbc`: turn SQL into dialplan functions

You want to look up the name of a customer from the calling number. That means executing SQL partway through the dialplan and using the result. `func_odbc` defines SQL as a function of the form `ODBC_NAME(arguments)`.

## Reading

In `func_odbc.conf`, write the name of the function and the SQL to execute.

```ini
; /etc/asterisk/func_odbc.conf
[CUSTOMER]
dsn=asterisk
readsql=SELECT name FROM customers WHERE number='${SQL_ESC(${ARG1})}'
```

`[CUSTOMER]` becomes the function `ODBC_CUSTOMER()` (`ODBC_` is put before the name). `dsn` is the name of the connection in `res_odbc.conf`. `readsql` is the SQL for reading, and `${ARG1}` is replaced by the first argument of the function.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 900,1,NoOp(known: ${ODBC_CUSTOMER(5550123)} unknown: [${ODBC_CUSTOMER(5550000)}])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
known: Acme Trading unknown: []
```

A registered number returns the name, and a number that is not registered returns an empty string.

## `SQL_ESC()`: prevent SQL injection

The arguments of a function can contain values that the caller decides (the caller ID, the digits entered). Embedding such a value directly in SQL allows SQL injection. Compare a definition that does not wrap `${ARG1}` in `SQL_ESC()` with one that does.

```ini

[UNSAFE]
dsn=asterisk
readsql=SELECT name FROM customers WHERE number='${ARG1}'
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 901,1,NoOp(safe: [${ODBC_CUSTOMER(5550000' OR '1'='1)}])
 same => n,NoOp(unsafe: [${ODBC_UNSAFE(5550000' OR '1'='1)}])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
safe: []
unsafe: [Acme Trading]
```

The value passed was a nonexistent number with `' OR '1'='1` appended. The definition wrapped in `SQL_ESC()` (safe) returned an empty string. In the definition without it (unsafe), the `WHERE` condition became always true, and the function returned the first row of the table (`Acme Trading`). **When you embed `${ARG1}` in SQL, always wrap it as `${SQL_ESC(${ARG1})}`.** The same care is needed in both `readsql` and `writesql`.

## Writing

Write the SQL for writing in `writesql`. The value to write is received as `${VAL1}`.

```ini

[SETCUSTOMER]
dsn=asterisk
writesql=INSERT OR REPLACE INTO customers(number, name) VALUES ('${SQL_ESC(${ARG1})}', '${SQL_ESC(${VAL1})}')
```

`INSERT OR REPLACE` is the SQLite syntax. With MariaDB use `REPLACE INTO`, and with PostgreSQL `INSERT ... ON CONFLICT`. When you `Set()` a value to the function, `writesql` is executed.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 902,1,Set(ODBC_SETCUSTOMER(5550777)=Test Shop)
 same => n,NoOp(registered: ${ODBC_CUSTOMER(5550777)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
registered: Test Shop
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 'SELECT * FROM customers'
5550123|Acme Trading
5550199|Example Inc.
5550777|Test Shop
```

The row written with `Set()` went into the database table and could be read back through a function in the same way.

## When to use it

- Look up the customer name from the caller ID and put it in `CALLERID(name)`.
- Manage the business hours and the list of holidays in database tables, and refer to them from the dialplan.
- Create a table of blocked numbers and check incoming numbers against it.

`readsql` can also be SQL that returns several rows or several columns (`ODBC_FETCH()`). In that case too, the results are handled as strings, row by row. SQL that returns a large number of rows holds up the processing of the call for a long time.
