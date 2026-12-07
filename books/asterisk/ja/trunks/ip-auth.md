# IP 認証のトランク

固定の IP アドレスで事業者とつなぐ契約では、登録もパスワードも要らない。事業者が PBX の IP アドレスから来た通話を、契約者のものとして受け付ける。

## 事業者の側

事業者の `itsp` は `192.168.50.10`（PBX）から来た通話を、`acme` の通話として扱う。

```ini
; itsp: /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[acme]
type=endpoint
context=from-acme
disallow=all
allow=ulaw
aors=acme

[acme]
type=aor
contact=sip:192.168.50.10

[acme]
type=identify
endpoint=acme
match=192.168.50.10
```

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(acme から ${EXTEN})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

## PBX の側

PBX の設定は登録型から、`registration` と `auth` をなくした形になる。

```ini

[itsp]
type=aor
contact=sip:192.168.50.20

[itsp]
type=endpoint
transport=transport-udp
context=from-itsp
disallow=all
allow=ulaw
aors=itsp

[itsp]
type=identify
endpoint=itsp
match=192.168.50.20
```

`endpoint` に `auth` も `outbound_auth` もない。相手の身元は `identify` の送信元 IP アドレスだけで決める。事業者によっては、`From` に自分の電話番号を要求する。そのときは、`from_user` に電話番号を書く。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => _0X.,1,Dial(PJSIP/${EXTEN:1}@itsp,60)
 same => n,Hangup()

[from-itsp]
exten => 5550100,1,Dial(PJSIP/alice,30)
 same => n,Hangup()
exten => _X.,1,Hangup()
```

```console
$ asterisk -rx 'pjsip show identifies'

 Identify:  <Identify/Endpoint...........................................................>
      Match:  <criteria...........................>
==========================================================================================

 Identify:  itsp/itsp
      Match: 192.168.50.20/32


Objects found: 1
```

alice が外線の番号（`0` に続けて `5550123`）を発信する。

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:03:32] VERBOSE[52441][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,60") in new stack
[Dec  7 13:03:32] VERBOSE[52441][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:03:32] VERBOSE[28148][C-00000001] pbx.c: Executing [5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "acme から 5550123") in new stack
```

PBX の `Dial(PJSIP/5550123@itsp,60)` に、事業者の側が `from-acme` の `5550123` で応えた。

## 入口を絞る

**`identify` が受け入れるのは、IP アドレスだけである。パスワードによる確認がないので、`match` の範囲を広げるほど、攻撃を受ける範囲が広がる。** `match` は、事業者のホストの IP アドレスか、事業者が公表している小さなネットワークの範囲だけにする。`match=0.0.0.0/0` のように広く書くと、インターネットのどこからでも、事業者の通話として受け付けてしまう。事業者以外から来た通話は、`identify` に当てはまらず、匿名の通話として扱われる（[「セキュリティ」](../security/README.md)の章）。
