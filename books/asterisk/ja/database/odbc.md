# ODBC をつなぐ

Asterisk からデータベースを使う、最初の一歩は ODBC の接続を作ることである。三つの設定ファイルがかかわる。

## 構成

| ファイル | 内容 |
|---|---|
| `/etc/odbcinst.ini` | ODBC のドライバー（データベースの種類ごと）の登録。ドライバーのパッケージが書く |
| `/etc/odbc.ini` | DSN（Data Source Name）の定義。どのドライバーで、どのデータベースにつなぐか |
| `/etc/asterisk/res_odbc.conf` | Asterisk が使う接続。DSN の名前を書く |

## ドライバーを確かめる

```console
$ odbcinst -q -d
[SQLite]
[SQLite3]
```

`SQLite3` のドライバーが登録されている（Debian の `libsqliteodbc` パッケージが入れた）。MariaDB や PostgreSQL には、それぞれ、ドライバーのパッケージ（`odbc-mariadb`、`odbc-postgresql` など）がある。

## データベースと DSN を作る

試験用の SQLite のデータベースに、顧客の表を作る。ファイルは、`asterisk` ユーザーが書き込めるようにする。

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE customers(number TEXT PRIMARY KEY, name TEXT); INSERT INTO customers VALUES ('5550123','Acme 商事'),('5550199','Example 株式会社');"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

DSN `asterisk` を、`/etc/odbc.ini` に書く。

```ini
; /etc/odbc.ini
[asterisk]
Description=Asterisk SQLite database
Driver=SQLite3
Database=/var/lib/asterisk/pbx.sqlite3
Timeout=2000
```

`isql` コマンドで、Asterisk を介さずに、接続できることを先に確かめる。

```console
$ bash -c "echo 'SELECT number, name FROM customers' | isql -b -d'|' asterisk"
5550123|Acme 商事
5550199|Example 株式会社
```

`|` で区切られた行が返れば、ODBC の側は動いている。ここがうまくいかないうちは、Asterisk の設定には進まない。

## `res_odbc.conf` を書く

```ini
; /etc/asterisk/res_odbc.conf
[asterisk]
enabled => yes
dsn => asterisk
pre-connect => yes
```

セクションの名前（`asterisk`）が Asterisk の側から使うときの接続の名前である。`dsn` に、`odbc.ini` の DSN の名前を書く。`pre-connect => yes` は、起動のときに接続を作っておく。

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

`Number of active connections: 1` が、接続が作られたことを示す。`username` と `password` は MariaDB や PostgreSQL のように、データベースに認証がある場合に、`res_odbc.conf` に書く。

## 気をつけること

**データベースへの接続は Asterisk の通話処理の途中で行われる。** データベースが遅い、または止まっていると、通話の処理もそこで待たされる。接続の失敗は `full` ログの警告に出る。データベースを使う機能は、止まっても通話そのもの（内線どうしの通話）は続けられるように、設計する。たとえば、顧客名を引く処理が失敗しても、電話はつなぐ。

SQLite は、一つのファイルを複数のプロセスが書き込むのに向かず、本番の PBX には MariaDB や PostgreSQL のような、サーバー型のデータベースを使う。本書で SQLite を使うのは、検証を、一台のコンテナで完結させるためである。
