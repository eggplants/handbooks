# AstDB: 内蔵のデータベース

「この内線は、いま転送中」という状態を、ダイヤルプランの外に覚えさせたい。設定ファイルを書き換えて、再読み込みするほどの変更ではない。Asterisk には、再起動しても残る、小さなキーと値のデータベース（AstDB）が組み込まれている。

## キーは「ファミリー/キー」

AstDB の項目は `ファミリー/キー` の形のキーと、文字列の値の組である。ファミリーは項目をまとめる名前で、たとえば、転送先の設定なら `cfwd` というファミリーに、内線ごとのキーを入れる。

ダイヤルプランからは `DB()` 関数で読み書きし、`DB_EXISTS()` で存在を調べ、`DB_DELETE()` で消す。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 831,1,Set(DB(cfwd/100)=200)
 same => n,NoOp(読む: ${DB(cfwd/100)} 存在: ${DB_EXISTS(cfwd/100)} 別のキー: ${DB_EXISTS(cfwd/999)})
 same => n,Set(DB_DELETE(cfwd/100)=)
 same => n,NoOp(消したあと: ${DB_EXISTS(cfwd/100)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
読む: 200 存在: 1 別のキー: 0
消したあと: 0
```

`cfwd/100` に `200` を入れ、読み出し、存在を確かめて、消した。`DB_EXISTS()` は、あれば 1、なければ 0 を返す。

## CLI から操作する

CLI の `database` コマンドでも、同じ項目を読み書きできる。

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

`database show` は、ファミリーで絞って一覧する。引数を省くと、全部を出す。

## 転送の設定に使う

AstDB は電話機の設定の「呼び出しを別の内線へ転送する」のような、頻繁に変わって、停電のあとも残ってほしい状態に向く。次は内線 `100` に着信したとき、`cfwd/100` に転送先が入っていれば、そちらへ回す例である。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,GotoIf(${DB_EXISTS(cfwd/100)}?forward)
 same => n,Dial(PJSIP/alice,20)
 same => n,Hangup()
 same => n(forward),NoOp(転送先 ${DB(cfwd/100)})
 same => n,Dial(PJSIP/${DB(cfwd/100)},20)
 same => n,Hangup()
```

転送先の設定を、電話機から入力して AstDB に書き込む番号（たとえば `*72` に転送先を続けてダイヤルする）は、`Set(DB(...)=...)` と、番号の一部を取り出す `${EXTEN:3}` の組み合わせで作れる。

## 保存先

AstDB は SQLite3 のファイル（`/var/lib/asterisk/astdb.sqlite3`）に保存される。Asterisk を止めても、再起動しても残る。

```console
$ ls -l /var/lib/asterisk/astdb.sqlite3
-rw-r--r-- 1 asterisk asterisk 12288 Dec  7 13:21 /var/lib/asterisk/astdb.sqlite3
$ sqlite3 /var/lib/asterisk/astdb.sqlite3 '.schema astdb'
CREATE TABLE astdb(key TEXT, value TEXT, PRIMARY KEY(key));
```

表は `key` と `value` の二列だけである。`key` には、`/cfwd/100` のように、先頭に `/` の付いたキーが入る。

**AstDB に入れた値は通話の記録や通話のデータとは別に、いつまでも残る。** 使い終わった項目を消さないと、増え続ける。たとえば、通話ごとに作った項目を、通話が終わったら `DB_DELETE()` で消す。大量のデータや、複数の PBX で共有するデータには、AstDB ではなく、外部のデータベースを使う（[「データベース連携」](../database/README.md)）。
