# `func_odbc`: SQL をダイヤルプラン関数にする

かかってきた番号から、顧客の名前を引きたい。ダイヤルプランの途中で、SQL を実行して、結果を使う。`func_odbc` は、SQL を、`ODBC_名前(引数)` という関数として定義する。

## 読み出す

`func_odbc.conf` に、関数の名前と、実行する SQL を書く。

```ini
; /etc/asterisk/func_odbc.conf
[CUSTOMER]
dsn=asterisk
readsql=SELECT name FROM customers WHERE number='${SQL_ESC(${ARG1})}'
```

`[CUSTOMER]` が、関数 `ODBC_CUSTOMER()` になる（名前の前に `ODBC_` が付く）。`dsn` は、`res_odbc.conf` の接続の名前である。`readsql` が、読み出しの SQL で、`${ARG1}` は、関数の最初の引数に置き換わる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 900,1,NoOp(既知: ${ODBC_CUSTOMER(5550123)} 未知: [${ODBC_CUSTOMER(5550000)}])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
既知: Acme 商事 未知: []
```

登録した番号は名前が返り、登録のない番号は空になる。

## `SQL_ESC()`: SQL インジェクションを防ぐ

関数の引数には、かけてきた人が決める値（発信者番号、入力した桁）が入りうる。その値を、そのまま SQL に埋め込むと、SQL インジェクションができる。`${ARG1}` を `SQL_ESC()` で囲まない定義と、囲む定義を比べる。

```ini

[UNSAFE]
dsn=asterisk
readsql=SELECT name FROM customers WHERE number='${ARG1}'
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 901,1,NoOp(安全: [${ODBC_CUSTOMER(5550000' OR '1'='1)}])
 same => n,NoOp(危険: [${ODBC_UNSAFE(5550000' OR '1'='1)}])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
安全: []
危険: [Acme 商事]
```

存在しない番号に、`' OR '1'='1` を付け足した値を渡した。`SQL_ESC()` で囲んだ定義（安全）は空を返した。囲まない定義（危険）は、`WHERE` の条件が常に真になり、表の最初の行（`Acme 商事`）を返してしまった。**`${ARG1}` を SQL に埋め込むときは、必ず `${SQL_ESC(${ARG1})}` で囲む。** `readsql` にも `writesql` にも同じ注意が要る。

## 書き込む

`writesql` に、書き込みの SQL を書く。書き込む値は `${VAL1}` で受ける。

```ini

[SETCUSTOMER]
dsn=asterisk
writesql=INSERT OR REPLACE INTO customers(number, name) VALUES ('${SQL_ESC(${ARG1})}', '${SQL_ESC(${VAL1})}')
```

`INSERT OR REPLACE` は SQLite の書き方で、MariaDB なら `REPLACE INTO`、PostgreSQL なら `INSERT ... ON CONFLICT` を使う。関数に値を `Set()` すると、`writesql` が実行される。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 902,1,Set(ODBC_SETCUSTOMER(5550777)=テスト商店)
 same => n,NoOp(登録した: ${ODBC_CUSTOMER(5550777)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
登録した: テスト商店
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 'SELECT * FROM customers'
5550123|Acme 商事
5550199|Example 株式会社
5550777|テスト商店
```

`Set()` で書いた行がデータベースの表に入り、同じ関数で読み戻せた。

## 使いどころ

- 発信者番号から、顧客名を引いて、`CALLERID(name)` に入れる。
- 営業時間、休日の一覧を、データベースの表で管理し、ダイヤルプランから参照する。
- 着信拒否の番号の表を作り、かかってきた番号を照合する。

`readsql` は、複数の行や、複数の列を返す SQL も書ける（`ODBC_FETCH()`）。このときも、結果は行ごとの文字列として扱われる。大量の行を返す SQL は通話の処理を、長く止める。
