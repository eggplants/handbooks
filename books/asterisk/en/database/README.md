# Database integration

You want to look up the name of the calling company from its phone number and show it on the receptionist's screen. You want to manage the settings of extensions in database tables instead of configuration files. You want to aggregate call records with SQL. All of these can be done with the features that tie Asterisk to a database.

The way in through which Asterisk connects to an external database is ODBC. ODBC is a standard mechanism for executing SQL in the same way regardless of the kind of database (MariaDB, PostgreSQL, SQLite, and so on), and on Linux `unixODBC` implements it. `res_odbc` in Asterisk holds the ODBC connections, and other modules use them.

![Asterisk modules go through res_odbc and connect to the database through the ODBC driver](../images/database-layers.svg)

The modules that use a connection serve three purposes.

- `func_odbc`: turns SQL into dialplan functions. A call can read from the database and write to it partway through.
- Realtime configuration (`res_config_odbc`): reads the settings of PJSIP extensions and queues from database tables instead of configuration files.
- Call records (`cdr_adaptive_odbc`) and the queue log: writes the records of calls to database tables.

All the examples in this chapter connect to an SQLite database with the ODBC driver for SQLite. Written in the same way, with a different DSN and driver, they also connect to MariaDB or PostgreSQL, but those servers were not run and verified in the environment of this book.
