# ダイヤルプランの落とし穴

SIP の認証と ACL で、入口を絞っても、中に入れた通話がダイヤルプランの中で、どこまで進めるかは別の問題である。[「攻撃を受ける入口を絞る」](hardening.md)では、`[anonymous]` のエンドポイントを作ると、認証のない通話が、外線に発信できた。この章ではダイヤルプランの側の問題を、三つ見る。

## コンテキストで通れる範囲を絞る

エンドポイントの `context` は、その通話が入れる、ダイヤルプランの範囲である。外線へ発信できるコンテキストには、内線の電話機だけが入れるようにする。誰かを入れざるをえないエンドポイント（`anonymous` など）は、外線発信を含まないコンテキストに入れる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

[from-anonymous]
exten => 100,1,Dial(PJSIP/alice,30)
exten => _X.,1,Hangup()
```

`[from-anonymous]` は、alice の内線の `100` だけに、つながる。それ以外の番号は切る。`[anonymous]` を、このコンテキストに向けて、同じ要求を送る。

```ini

[anonymous]
type=endpoint
context=from-anonymous
disallow=all
allow=ulaw
```

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //'"
[05550123@from-anonymous:1] Hangup("PJSIP/anonymous-00000000", "") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
0
```

`mallory` の要求は、`[from-anonymous]` の `_X.` に当たって切られ、`itsp` には、何も届いていない。同じ `anonymous` でも、`context` を絞ると、外線へは出られない。

## 入力された値をシェルに渡さない

かけてきた人が決められる値がある。発信者の表示名（`CALLERID(name)`）や、ボタンで入力した桁である。この値を、`System()` のようなシェルを起動するアプリケーションに、そのまま渡すと、かけてきた人が、PBX の上で、コマンドを実行できる。

発信者の名前を、ファイルに記録するダイヤルプランを書く。

```ini
; /etc/asterisk/extensions.conf
[from-anonymous]
exten => 200,1,Answer()
 same => n,System(echo ${CALLERID(name)} >> /tmp/callers.log)
 same => n,Hangup()
exten => 201,1,Answer()
 same => n,Set(SAFE=${FILTER(0-9a-zA-Z ,${CALLERID(name)})})
 same => n,System(echo ${SAFE} >> /tmp/callers2.log)
 same => n,Hangup()
```

`mallory` から、表示名を `x; touch /tmp/pwned` にして、`200` へ電話する。SIP の表示名には `;` を含められる。

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 200 'x; touch /tmp/pwned'
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ ls -l /tmp/pwned
-rw-r--r-- 1 asterisk asterisk 0 Dec  7 13:49 /tmp/pwned
```

`/tmp/pwned` が作られた。`echo x` のあとの `;` で、シェルのコマンドが区切られて、後ろの `touch /tmp/pwned` が `asterisk` ユーザーの権限で実行された。同じ仕組みで、任意のコマンドが実行できる。

`201` は、`FILTER()` で、使える文字を、英数字と空白に絞ってから、渡している。同じ表示名で試す。

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 201 'x; touch /tmp/pwned2'
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ ls /tmp/pwned2
ls: cannot access '/tmp/pwned2': No such file or directory
$ cat /tmp/callers2.log
x touch tmppwned2
```

`/tmp/pwned2` は作られず、`;` と `/` が取り除かれた文字列が、記録された。

- **`System()`、`SHELL()`、`TrySystem()` などに、外から来た値を渡さない。** どうしても必要なら、`FILTER()` で、使える文字を絞ってから渡す。
- データベースの SQL に渡すときは、`SQL_ESC()` で囲む（[「`func_odbc`: SQL をダイヤルプラン関数にする」](../database/func-odbc.md)）。
- URL に入れるときは、`URIENCODE()` を通す（[「`CURL()` で外部のサービスを呼ぶ」](../ivr/curl.md)）。
- AGI や ARI のスクリプトに渡す値も、同じである。受け取った側で、シェルや SQL に渡す前に、検証する。

## 入力した桁をそのまま `Dial()` に渡さない

IVR で、内線番号を入力させて、そのままダイヤルする作りは、よく見かける。`Local/${EXT}@internal` のように、`internal` に渡すと、入力した桁が、外線発信（頭の `0`）にも当たってしまう。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

exten => 980,1,Answer()
 same => n,Read(EXT,,8,,1,5)
 same => n,Dial(Local/${EXT}@internal,20)
 same => n,Hangup()
exten => 981,1,Answer()
 same => n,Read(EXT,,8,,1,5)
 same => n,Dial(Local/${EXT}@staff,20)
 same => n,Hangup()

[staff]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
```

`980` は、入力した桁を、`internal` に渡す。`981` は、内線の番号だけを持つ `[staff]` に渡す。alice の電話機から、`980` にかけて、`05550123` と入力する。

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | tail -n 2 | cut -c1-110"
[980@internal:3] Dial("PJSIP/alice-00000003", "Local/05550123@internal,20") in new stack
[05550123@internal:1] Dial("Local/05550123@internal-00000000;2", "PJSIP/5550123@itsp,8") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
4
```

入力した `05550123` が `[05550123@internal]` の外線発信に当たり、`itsp` へ発信された。続けて、`981` で同じ入力を試す。

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | tail -n 2 | cut -c1-110"
[981@internal:3] Dial("PJSIP/alice-00000005", "Local/05550123@staff,20") in new stack
[981@internal:4] Hangup("PJSIP/alice-00000005", "") in new stack
$ bash -c "grep -c 'Executing' /var/log/asterisk/full"
0
```

`[staff]` には、`05550123` に当たる行がなく、`Dial()` は失敗して、`itsp` には届かなかった。**入力された値は通ってよい範囲だけを持つコンテキストにダイヤルする。** パターンを広く書いたコンテキスト（`_X.` や、外線発信を含む `internal`）には、渡さない。

- 外線発信は電話機ごと、時間帯ごとに、使える範囲を決める。たとえば、国際電話（頭の `010` など）の行を、特定の内線のコンテキストだけに置く。
- 発信の記録（CDR）を、日次で見て、普段と違う宛先がないかを確かめる（[「CDR と CEL: 通話の記録」](../logging/cdr-cel.md)）。
