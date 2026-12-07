# TLS: シグナリングを暗号化する

証明書ができた。電話機が TLS で登録し、通話の SIP のメッセージを暗号化して送れるように、Asterisk の待ち受けを足す。

## `transport-tls`: TLS で待ち受ける

UDP の `transport` に加えて、TLS の `transport` を `pjsip.conf` に足す。

```ini

[transport-tls]
type=transport
protocol=tls
bind=0.0.0.0:5061
cert_file=/etc/asterisk/keys/asterisk.crt
priv_key_file=/etc/asterisk/keys/asterisk.key
ca_list_file=/etc/asterisk/keys/ca.crt
method=tlsv1_2
```

| 項目 | 内容 |
|---|---|
| `protocol=tls` | TLS で待ち受ける。TLS の SIP は 5061 番ポート（TCP）が慣例である |
| `cert_file`、`priv_key_file` | サーバー証明書と、対応する秘密鍵 |
| `ca_list_file` | 信頼する CA の証明書のファイル |
| `method` | 使う TLS のバージョン。書かなければ、PJSIP の既定になる。公式のヘルプは、既定は現在 TLSv1 であり、将来変わるかもしれないと書いている。**古いバージョンを許さないよう、`tlsv1_2` のように明示する** |

Asterisk は `asterisk` ユーザーで動くので、鍵のファイルを、そのユーザーが読めるようにしておく。root が作ったままにしておくと、読み込みに失敗して、ログに `Transport: transport-tls: cert_file /etc/asterisk/keys/asterisk.crt is either missing or not readable` と出る。**設定に誤りのある `transport` は読み込みに失敗しても、Asterisk は動き続け、その `transport` だけがない状態になる。** 電話機が TLS でつながらないときは、まず `pjsip show transports` で、`transport` が存在するかを確かめる。

```console
$ chown -R asterisk:asterisk /etc/asterisk/keys
$ ls -l /etc/asterisk/keys/asterisk.key
-rw------- 1 asterisk asterisk 1704 Dec  7 12:49 /etc/asterisk/keys/asterisk.key
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show transports'

Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress....................>
==========================================================================================

Transport:  transport-tls             tls      0      0  0.0.0.0:5061
Transport:  transport-udp             udp      0      0  0.0.0.0:5060

Objects found: 2
```

`transport-tls` が `0.0.0.0:5061` で待ち受けている。次のように、`openssl s_client` で、TLS の接続と証明書の検証を、電話機を使わずに確かめられる。

```console
$ bash -c "echo | openssl s_client -connect 127.0.0.1:5061 -verify_hostname pbx.example.com -CAfile /etc/asterisk/keys/ca.crt 2>&1 | grep -E '^subject|^issuer|Verification:|Protocol  :'"
subject=CN=pbx.example.com, O=Acme
issuer=CN=Acme Private CA, O=Acme
Verification: OK
    Protocol  : TLSv1.2
```

`Verification: OK` は、証明書の検証が通ったことを、`Protocol` は TLS のバージョンを表す。

## 電話機を TLS で登録する

alice の電話機に、サーバーのアドレスを `192.168.50.10`、トランスポートを TLS（ポート 5061）として登録させる。bob はこれまでどおり UDP で登録する。

```console
$ ss -tn state established '( sport = :5061 )'
Recv-Q Send-Q Local Address:Port  Peer Address:Port
0      0      192.168.50.10:5061 192.168.50.31:45656
```

alice の電話機が `192.168.50.10:5061` への TCP の接続を一本張っている。ここを SIP のメッセージが通る。電話機が TLS でつながらなければ、この表は空になる。

## TLS で登録した電話機へ発信する

alice（TLS）、bob（UDP）が互いに電話できるように、ダイヤルプランを書く。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 601,1,Answer()
 same => n,Wait(10)
 same => n,Hangup()
```

bob から alice（`100`）へ電話する。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
0 active channels
0 active calls
1 call processed
$ grep -E 'WARNING' /var/log/asterisk/full | cut -c1-150
[Dec  7 12:50:34] WARNING[49025] pjproject: 	                   SSL SSL_ERROR_SSL (Handshake): Level: 0 err: <167773200> <error:0A000410:SSL routines:
```

alice の電話機が鳴らず、`WARNING` に TLS のハンドシェイクの失敗が出ている。alice が登録した Contact は、`192.168.50.31:5061`（電話機が申告したアドレス）である。Asterisk は alice に電話をつなぐために、そのアドレスへ新しく TLS の接続を張ろうとした。電話機は自分から Asterisk へ接続するだけで、外からの TLS の接続を待ち受けていないので、失敗する。

この問題は、電話機が登録に使った接続を、Asterisk が再利用できれば解決する。`endpoint` に `rewrite_contact=yes` を書くと、Asterisk は、登録された Contact のアドレスを、REGISTER が届いた送信元のアドレスとポートに書き換える。以降の発信はその接続に向けて送られる。

```console
$ sed -i '0,/^type=endpoint/s//type=endpoint\nrewrite_contact=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

alice の電話機に登録し直させて、保存されている Contact を見る。

```console
$ bash -c "asterisk -rx 'database show registrar' | head -n 1 | tr ',' '\n' | grep -E '\"uri\"'"
"uri":"sip:alice-0x5f685e513530@192.168.50.31:5061;transport=tls"
$ grep 'max contacts' /var/log/asterisk/full
[Dec  7 12:50:39] WARNING[49020] res_pjsip_registrar.c: Registration attempt from endpoint 'alice' (192.168.50.31:45656) to AOR 'alice' will exceed max contacts of 1
```

Contact は書き換わらなかった。書き換えた Contact（接続の送信元のポート）は、すでにある Contact（電話機が申告した 5061）と URI が違うので、Asterisk は、別の Contact を足そうとする登録と見なす。`max_contacts=1` の `aor` はそれを上限を超える登録として拒否した。**`rewrite_contact` を変えた直後は、古い Contact が期限切れになるまで、登録が通らない。** `aor` に `remove_existing=yes` を書くと、古い Contact を押しのけて、新しい Contact を登録できる。

```console
$ sed -i '0,/^type=aor/s//type=aor\nremove_existing=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ bash -c "asterisk -rx 'database show registrar' | head -n 1 | tr ',' '\n' | grep -E '\"uri\"'"
"uri":"sip:alice-0x5f685e5f6030@192.168.50.31:45656;transport=TLS"
```

Contact の URI が電話機の申告した 5061 ではなく、接続の送信元のポートになった。もう一度電話する。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             (None)                           Up      AppDial((Outgoing Line))
PJSIP/bob-00000002                                               100@internal:1                   Up      Dial(PJSIP/alice,30)
2 active channels
1 active call
2 calls processed
```

alice の電話機が鳴って、通話できた。NAT の内側にある電話機にも、同じ設定が使える（[「NAT の内側にある PBX」](../trunks/nat.md)）。

## TLS で守られる範囲

TLS で守られるのは、電話機と Asterisk のあいだの SIP のメッセージである。音声の RTP は TLS では守られない。音声も守るには、SRTP を使う（[「SRTP: 音声を暗号化する」](srtp.md)）。
