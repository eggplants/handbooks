# NAT の内側にある PBX

事業者に発信すると、電話はつながるのに、声がどちらにも聞こえない。PBX が NAT（アドレス変換）の内側にあるときに、よく起きる。

## 何が起きるのか

PBX は `192.168.50.10` のようなプライベートアドレスを持つ。この PBX がインターネットの向こうの事業者へ SIP のメッセージを送ると、メッセージの中（`Via`、`Contact`、SDP の `c=` の行）に、プライベートアドレスが書かれる。事業者はそのアドレスへ返事や音声を送ろうとするが、プライベートアドレスはインターネットの上では届かない。

対策は二つの部分に分かれる。メッセージの中のアドレスを、ルーターの外側のアドレス（公開アドレス）に書き換えること。そして、ルーターに、SIP と音声のポートを PBX へ転送する設定を入れることである。前者は Asterisk の設定、後者はルーターの設定である。

## `local_net` と外側のアドレス

`transport` に、次の三つの項目を書く。

| 項目 | 内容 |
|---|---|
| `local_net` | 内側（LAN）のネットワーク。CIDR で書く。複数書ける |
| `external_signaling_address` | SIP のメッセージ（`Via`、`Contact`）に書く外側のアドレス |
| `external_media_address` | SDP の `c=` の行に書く、音声の外側のアドレス |

この環境では事業者役の `itsp` も同じ `192.168.50.0/24` の中にいる。そこで、`itsp` を「外側にいる」ことにするために、`local_net` を、PBX 自身と、一部の電話機（bob と carol）の範囲だけにする。実際の環境では `local_net` に、LAN のネットワーク全体（`192.168.0.0/16` など）を書く。公開アドレスには文書用に確保された `203.0.113.10` を使った。

```console
$ sed -i 's/^bind=0.0.0.0$/bind=0.0.0.0\nlocal_net=192.168.50.0\/28\nlocal_net=192.168.50.32\/27\nexternal_media_address=203.0.113.10\nexternal_signaling_address=203.0.113.10/' /etc/asterisk/pjsip.conf
$ sed -n 1,10p /etc/asterisk/pjsip.conf
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0
local_net=192.168.50.0/28
local_net=192.168.50.32/27
external_media_address=203.0.113.10
external_signaling_address=203.0.113.10
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

bob が外線（`itsp`）へ発信したときの、PBX が事業者へ送る `INVITE` を見る。

```console
$ bash -c "grep -A25 -m1 'Transmitting SIP request.*UDP:192.168.50.20' /var/log/asterisk/full | grep -E '^(INVITE|Via|Contact|c=IN)'"
INVITE sip:5550123@192.168.50.20 SIP/2.0
Via: SIP/2.0/UDP 203.0.113.10:5060;rport;branch=z9hG4bKPj36da6bf4-498c-411c-803d-24215f8f5a45
Contact: <sip:acme@203.0.113.10:5060>
c=IN IP4 203.0.113.10
```

`Via` と `Contact` の `192.168.50.10` が `203.0.113.10` に、SDP の `c=IN IP4` も `203.0.113.10` に書き換わっている。事業者が音声を送る先として、公開アドレスが伝わる。

同じ PBX から、`local_net` の中にいる carol（内線 `300`）へ発信すると、書き換えは起きない。

```console
$ bash -c "grep -A25 -m1 'Transmitting SIP request.*UDP:192.168.50.33' /var/log/asterisk/full | grep -E '^(INVITE|Contact|c=IN)'"
INVITE sip:carol-0x5d1455cd8b80@192.168.50.33:5060 SIP/2.0
Contact: <sip:asterisk@192.168.50.10:5060>
c=IN IP4 192.168.50.10
```

宛先が `local_net` の中にあるので、内側のアドレスのままである。**書き換えが起きる条件は二つある。宛先が `local_net` の外にあること（`Via` と `Contact` の書き換え）と、PBX 自身のアドレスが `local_net` の中にあること（SDP の書き換え）である。** PBX のアドレスが `local_net` に入っていないと、SIP のヘッダーだけが書き換わり、SDP は内側のアドレスのままになる。この場合は、声が届かない。確かめたところ、`local_net` に PBX のアドレスを入れずに書くと、まさにこの状態になった。

## ルーターの設定と電話機の側

Asterisk の設定のほかに、ルーターに、PBX への転送を設定する。

- SIP の待ち受けポート（UDP 5060、TLS なら TCP 5061）
- 音声のポートの範囲（`rtp.conf` の `rtpstart`、`rtpend`。サンプルは 10000 から 20000 まで、UDP）

NAT の外側にある電話機（外出先のスマートフォンなど）を内線にするときは、`endpoint` に、次の項目を書く。

| 項目 | 内容 |
|---|---|
| `rewrite_contact=yes` | 登録された Contact を、REGISTER の送信元のアドレスに書き換える（[「TLS: シグナリングを暗号化する」](../secure/tls.md)で使った） |
| `force_rport=yes` | 応答を、`Via` の `rport` に書かれたポートへ返す（既定で有効） |
| `rtp_symmetric=yes` | 最初に届いた RTP の送信元へ、音声を返す |
| `direct_media=no` | 音声を Asterisk 経由にする（[「最初の通話」](../pjsip/first-call.md)） |

NAT を越える通話で、アドレスを機器どうしで探し合う ICE（`ice_support=yes`）や、STUN、TURN を使う方法もある。

本書の環境は Docker のブリッジの上で動いていて、NAT を実際には挟んでいない。上の設定は、メッセージの中のアドレスが書き換わるところまでを確かめた。公開アドレスへ実際に音声が届くかどうかは、動かして確かめていない。
