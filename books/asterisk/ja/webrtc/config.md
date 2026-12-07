# Asterisk を WebRTC に対応させる

ブラウザーは、暗号化されていない接続からは、マイクを使わせない。そのため、WebRTC の入口は HTTPS（TLS）の上に作る。証明書は[「`ast_tls_cert`: 証明書を作る」](../secure/certificates.md)で作った、自前の CA と、`pbx.example.com` の証明書を使う。

## HTTPS で待ち受ける

Asterisk の WebSocket は、内蔵の HTTP サーバーの上で動く。`http.conf` に、TLS の待ち受けを足す。

```ini
; /etc/asterisk/http.conf
[general]
enabled=yes
bindaddr=127.0.0.1
bindport=8088
tlsenable=yes
tlsbindaddr=0.0.0.0:8089
tlscertfile=/etc/asterisk/keys/asterisk.crt
tlsprivatekey=/etc/asterisk/keys/asterisk.key
```

| 項目 | 内容 |
|---|---|
| `tlsenable` | HTTPS を有効にする |
| `tlsbindaddr` | HTTPS を待ち受けるアドレスとポート。8089 番が慣例である |
| `tlscertfile`、`tlsprivatekey` | サーバー証明書と秘密鍵 |

`bindaddr` と `bindport` の 8088 番（HTTP）は ARI の用途に、そのまま `127.0.0.1` に残している。

## `wss` の `transport` と WebRTC のエンドポイント

`pjsip.conf` に、`protocol=wss` の `transport` を足し、エンドポイントに `webrtc=yes` を付ける。

```ini

[transport-wss]
type=transport
protocol=wss
bind=0.0.0.0

[webuser]
type=endpoint
webrtc=yes
transport=transport-wss
context=internal
disallow=all
allow=ulaw
aors=webuser
auth=webuser

[webuser]
type=aor
max_contacts=1
remove_existing=yes

[webuser]
type=auth
auth_type=userpass
username=webuser
password=web-pass
```

`protocol=wss` の `transport` は、UDP や TLS の `transport` と違って、自分では、ポートを開かない。待ち受けるのは、`http.conf` の HTTPS で、`bind` は、`transport` の定義に必要なだけである。`webrtc=yes` は、WebRTC に必要な、エンドポイントの設定を、まとめて有効にする。

```console
$ chown -R asterisk:asterisk /etc/asterisk/keys
$ asterisk -rx 'module reload http'
Module 'http' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ bash -c "asterisk -rx 'http show status' | grep -E 'HTTPS?|ws'"
HTTP Server Status:
/phoneprov/... => Asterisk HTTP Phone Provisioning Tool
/ws => Asterisk HTTP WebSocket
$ ss -ltn 'sport = :8089'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      10           0.0.0.0:8089      0.0.0.0:*
$ asterisk -rx 'pjsip show transports'

Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress....................>
==========================================================================================

Transport:  transport-udp             udp      0      0  0.0.0.0:5060
Transport:  transport-wss             wss      0      0  0.0.0.0:5060

Objects found: 2
```

HTTPS が 8089 番で待ち受けて、`/ws` が WebSocket の URI として有効になっている。ブラウザーが接続する URL は、`wss://pbx.example.com:8089/ws` になる。

## `webrtc=yes` が有効にする設定

```console
$ bash -c "asterisk -rx 'pjsip show endpoint webuser' | grep -E '^ (bundle|dtls_setup|dtls_verify|dtls_auto_generate_cert|ice_support|media_encryption|media_use_received_transport|rtcp_mux|use_avpf) '"
 bundle                             : true
 dtls_auto_generate_cert            : Yes
 dtls_setup                         : actpass
 dtls_verify                        : Fingerprint
 ice_support                        : true
 media_encryption                   : dtls
 media_use_received_transport       : true
 rtcp_mux                           : true
 use_avpf                           : true
```

| 項目 | 値 | 内容 |
|---|---|---|
| `media_encryption` | `dtls` | 音声を DTLS-SRTP で暗号化する。ブラウザーは、暗号化されていない RTP を使わない |
| `dtls_verify` | `Fingerprint` | DTLS の証明書を、SDP の指紋で検証する。ブラウザーの証明書は、使い捨てで、認証局が署名していないため |
| `dtls_setup` | `actpass` | DTLS の接続の、どちら側が始めてもよい |
| `dtls_auto_generate_cert` | `Yes` | DTLS の証明書を、自動で作る。`dtls_cert_file` を指定しなくてもよい |
| `ice_support` | `true` | ICE で、通信できる経路を探す |
| `rtcp_mux` | `true` | RTP と RTCP を、一つのポートで流す |
| `use_avpf` | `true` | RTCP のフィードバックを使う（WebRTC のプロファイル） |
| `media_use_received_transport` | `true` | 受け取った SDP の通信路の指定を、そのまま返す |
| `bundle` | `true` | 複数のメディアを、一つの通信路にまとめる |

`webrtc=yes` を付けない通常のエンドポイント（alice など）では、`bundle`、`ice_support` などは `false`、`media_encryption` は `no`、`dtls_setup` は `active` である。`webrtc=yes` が、これらをまとめて切り替える（ソースの `res/res_pjsip/pjsip_configuration.c`）。DTLS の証明書の指定がなければ、自動で作る。`dtls_rekey` は、WebRTC では使えないので、指定されていても、警告を出して無効にする。

## WebSocket で登録する

WebRTC のブラウザーの代わりに、Python の WebSocket のクライアントで、`wss://127.0.0.1:8089/ws` に接続し、SIP の REGISTER を送る。サブプロトコルは `sip` で、1 回目の REGISTER は 401 で拒否され、nonce を使ったダイジェスト認証で、2 回目に認証する。

```python
# /usr/local/bin/ws-register.py
import asyncio
import hashlib
import re
import ssl
import subprocess

import websockets

URI = "wss://127.0.0.1:8089/ws"
USER, PASSWORD = "webuser", "web-pass"

def register(cseq, auth=None):
    lines = [
        "REGISTER sip:pbx.example.com SIP/2.0",
        "Via: SIP/2.0/WSS abc123.invalid;branch=z9hG4bK%d" % cseq,
        "Max-Forwards: 70",
        "From: <sip:webuser@pbx.example.com>;tag=web1",
        "To: <sip:webuser@pbx.example.com>",
        "Call-ID: web-call-id-1",
        "CSeq: %d REGISTER" % cseq,
        "Contact: <sip:web1@abc123.invalid;transport=ws>;expires=300",
    ]
    if auth:
        lines.append(auth)
    return "\r\n".join(lines) + "\r\nContent-Length: 0\r\n\r\n"

def digest(nonce, realm):
    h1 = hashlib.md5(f"{USER}:{realm}:{PASSWORD}".encode()).hexdigest()
    h2 = hashlib.md5(b"REGISTER:sip:pbx.example.com").hexdigest()
    response = hashlib.md5(f"{h1}:{nonce}:{h2}".encode()).hexdigest()
    return (f'Authorization: Digest username="{USER}", realm="{realm}", '
            f'nonce="{nonce}", uri="sip:pbx.example.com", response="{response}"')

async def main():
    ctx = ssl.create_default_context(cafile="/etc/asterisk/keys/ca.crt")
    async with websockets.connect(URI, ssl=ctx, server_hostname="pbx.example.com",
                                  subprotocols=["sip"]) as ws:
        print("subprotocol:", ws.subprotocol)
        await ws.send(register(1))
        reply = await ws.recv()
        print(reply.split("\r\n")[0])
        nonce = re.search(r'nonce="([^"]+)"', reply).group(1)
        realm = re.search(r'realm="([^"]+)"', reply).group(1)
        await ws.send(register(2, digest(nonce, realm)))
        reply = await ws.recv()
        print(reply.split("\r\n")[0])
        await asyncio.sleep(1)
        out = subprocess.run(["asterisk", "-rx", "pjsip show contacts"],
                             capture_output=True, text=True).stdout
        print("\n".join(l for l in out.splitlines() if "webuser" in l))

asyncio.run(main())
```

これは、ブラウザーの SIP ライブラリが内部でしていることを、そのまま書いたものである。`Via` と `Contact` のホスト名が `.invalid` なのは、ブラウザーが自分のアドレスを知らないので、実在しない名前を入れているためである。

```console
$ python3 /usr/local/bin/ws-register.py
subprotocol: sip
SIP/2.0 401 Unauthorized
SIP/2.0 200 OK
  Contact:  webuser/sip:web1@127.0.0.1:46266;transport=ws; a521b52816 NonQual        -nan
```

`subprotocol: sip` で WebSocket が確立し、最初の REGISTER は `401 Unauthorized`、認証付きの 2 回目は `200 OK` になった。`pjsip show contacts` に、`webuser` の `Contact` が現れ、ホスト名の `abc123.invalid` が接続元のアドレスとポートに書き換わっている。

WebSocket の接続を閉じると、この `Contact` は消える。

```console
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c webuser"
0
```

登録が WebSocket の接続と結びついているので、ブラウザーのタブを閉じると、電話が不在になる。

## 動かしていないもの

- ブラウザー（SIP.js、JsSIP）による、実際の発信と着信。
- ICE（STUN、TURN）の設定。NAT の内側にある、ブラウザーと PBX がつながるには、`rtp.conf` の `stunaddr` と `turnaddr` が要る。サンプルの `icesupport` の既定は `false` だが、`webrtc=yes` のエンドポイントは `ice_support=true` になる。
- Opus。`core show codecs` に Opus は定義されているが、本書の環境には、Opus と G.711 を相互に変換するモジュールがない。ブラウザーは G.711（PCMU、PCMA）も使える。

## 気をつけること

- **ブラウザーに見せる証明書は、ブラウザーが信頼する認証局のものにする。** 自前の CA はブラウザーに、あらかじめ信頼させない限り、接続が拒否される。公開の PBX には Let's Encrypt などの証明書を使う。
- **HTTPS のポート（8089）を、インターネットに公開すると、SIP の登録の総当たりの攻撃を受ける。** WebSocket の入口も UDP の SIP と同じく、パスワードの強さと接続元の制限で守る（[「セキュリティ」](../security/README.md)）。
