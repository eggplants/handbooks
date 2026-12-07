# リアルタイム設定

内線を一台追加するたびに、`pjsip.conf` を書き換えて、再読み込みするのは手間である。外のシステムから、内線を登録する、設定を変えるには、設定をデータベースの表に置くのが向く。Asterisk が設定ファイルのかわりに、データベースを読む仕組みを、リアルタイム（Realtime）設定と呼ぶ。

## PJSIP の設定をデータベースから読む

PJSIP の設定は Sorcery というフレームワークで、読み込み元を差し替えられる。`sorcery.conf` に、オブジェクトの種類ごとの読み込み元を書き、`extconfig.conf` に、リアルタイムの表と接続の対応を書く。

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

`endpoint=config,pjsip.conf,...` の行は、設定ファイルからも読むこと、`endpoint=realtime,ps_endpoints` の行は、続けてデータベースの `ps_endpoints` 表からも読むことを意味する。`extconfig.conf` の `ps_endpoints => odbc,asterisk` は「表 `ps_endpoints` は、ODBC の接続 `asterisk` から読む」である。

表を作って、内線 `dave` を一つ入れる。PJSIP が使う表の完全な定義は、Asterisk のソースの `contrib/ast-db-manage`（Alembic の移行スクリプト）にある。ここでは、動かすのに必要な最小限の列だけを持つ表を作った。

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "CREATE TABLE ps_endpoints(id TEXT PRIMARY KEY, transport TEXT, aors TEXT, auth TEXT, context TEXT, disallow TEXT, allow TEXT, direct_media TEXT); CREATE TABLE ps_auths(id TEXT PRIMARY KEY, auth_type TEXT, username TEXT, password TEXT); CREATE TABLE ps_aors(id TEXT PRIMARY KEY, max_contacts INTEGER, qualify_frequency INTEGER, remove_existing TEXT);"
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "INSERT INTO ps_endpoints(id,aors,auth,context,disallow,allow) VALUES ('dave','dave','dave','internal','all','ulaw'); INSERT INTO ps_auths(id,auth_type,username,password) VALUES ('dave','userpass','dave','dave-pass'); INSERT INTO ps_aors(id,max_contacts) VALUES ('dave','1');"
$ chown asterisk:asterisk /var/lib/asterisk/pbx.sqlite3
```

**`sorcery.conf` と `extconfig.conf` の変更は `module reload` では反映されず、Asterisk の再起動が要る。** 再起動してから、確かめる。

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

`pjsip.conf` に `dave` を書いていないのに、`dave` の `endpoint` が存在する。データベースの行から作られた。`core show config mappings` の `===>` の行がリアルタイムの対応である。

## 登録と設定の変更

`dave` の電話機がデータベースの認証情報（`dave-pass`）で登録できる。

```console
$ bash -c "asterisk -rx 'pjsip show endpoints' | grep -A4 'Endpoint:  dave'"
 Endpoint:  dave                                                 Not in use    0 of inf
     InAuth:  dave/dave
        Aor:  dave                                               1
      Contact:  dave/sip:dave-0x5d1455ae4e00@192.168.50.33 d3a7126773 NonQual        -nan
```

次に、データベースの行を書き換える。再読み込みはしない。

```console
$ sqlite3 /var/lib/asterisk/pbx.sqlite3 "UPDATE ps_endpoints SET context='other' WHERE id='dave'"
$ bash -c "asterisk -rx 'pjsip show endpoint dave' | grep -E '^ context'"
 context                            : other
```

`context` が `other` に変わった。リアルタイムの設定は使われる時点でデータベースを引くので、再読み込みを待たずに反映される。内線の追加や変更を、Web の管理画面や、別のシステムから、データベースの書き換えだけで行える。

## 向いているものと向いていないもの

**リアルタイム設定は、データベースが止まると、内線の認証も止まる。** データベースが止まっても動かしたい内線（受付や、緊急の連絡先）は、`pjsip.conf` に書いておく。ダイヤルプランまで、リアルタイムの拡張（`pbx_realtime`）で書く方法もあるが、公式のサンプルはダイヤルプランには `func_odbc` による読み出しを推奨している。複雑な設定を、データベースで管理したいなら、PJSIP のように、変更の頻度が高い部分だけを、リアルタイムにする。

動かしていないもの: PJSIP の `ps_contacts` 表への登録の保存（本書の例では、登録された居場所は AstDB に保存される）、`ps_*` 表の全列の定義と、Alembic による作成。
