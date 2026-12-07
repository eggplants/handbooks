# 攻撃を受ける入口を絞る

インターネットに SIP のポートを開けると、知らない相手からの要求が、ログに並ぶ。まず、そのような要求がどう扱われるかを見る。

## 知らない相手からの要求

攻撃者の役のコンテナ `mallory` から、SIP の要求を、一つ送る簡単なスクリプトを置く。要求の種類（`OPTIONS`、`REGISTER`、`INVITE`）、発信元のユーザー名、宛先、表示名を、引数で渡す。

```python
# /usr/local/bin/sip-probe.py
import socket
import sys
import time

method, user, target = sys.argv[1], sys.argv[2], sys.argv[3]
display = sys.argv[4] if len(sys.argv) > 4 else ""
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.settimeout(3)
sock.bind(("0.0.0.0", 0))
port = sock.getsockname()[1]
local_ip = socket.gethostbyname(socket.gethostname())
stamp = int(time.time() * 1000)
name = '"%s" ' % display if display else ""
msg = "\r\n".join([
    "%s sip:%s@192.168.50.10 SIP/2.0" % (method, target),
    "Via: SIP/2.0/UDP %s:%d;branch=z9hG4bK%d" % (local_ip, port, stamp),
    "Max-Forwards: 70",
    "From: %s<sip:%s@example.org>;tag=probe1" % (name, user),
    "To: <sip:%s@192.168.50.10>" % target,
    "Call-ID: probe-%s-%s-%d@probe" % (method, user, stamp),
    "CSeq: 1 %s" % method,
    "Contact: <sip:%s@%s:%d>" % (user, local_ip, port),
    "Content-Length: 0",
    "", "",
])
sock.sendto(msg.encode(), ("192.168.50.10", 5060))
seen = []
try:
    while True:
        data, _ = sock.recvfrom(4096)
        line = data.decode().split("\r\n")[0]
        if line not in seen:
            print(line)
            seen.append(line)
except socket.timeout:
    pass
```

内線の `alice` は存在し、`nosuchuser` は存在しない。どちらにも認証なしの `OPTIONS` を送る。

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS alice alice
SIP/2.0 401 Unauthorized
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 401 Unauthorized
```

どちらにも、`401 Unauthorized`（認証せよ）が返った。存在しない内線にも存在する内線と同じ応答を返す。攻撃者は応答の違いから、どの内線番号が存在するかを探れない。ただし、PBX のログには違いが残る。

```console
$ grep -a 'NOTICE' /var/log/asterisk/messages.log
[Dec  7 13:47:39] NOTICE[63517] res_pjsip/pjsip_distributor.c: Request 'OPTIONS' from '<sip:nosuchuser@example.org>' failed for '192.168.50.66:51612' (callid: probe-OPTIONS-nosuchuser-1796618859336@probe) - No matching endpoint found
```

存在しないユーザーの要求にだけ、`No matching endpoint found`（一致するエンドポイントがない）の通知が出た。送信元のアドレスとポートも入っている。

## `anonymous` のエンドポイントを作らない

PJSIP は要求の送り主を、`ip`、`username`、`anonymous` の順に調べて、エンドポイントを決める。

```console
$ asterisk -rx 'pjsip show settings' | grep endpoint_identifier_order
 endpoint_identifier_order                  : ip,username,anonymous
```

三つ目の `anonymous` はどれにも当てはまらなかった要求を、`[anonymous]` という名前のエンドポイントに割り当てる。このエンドポイントがなければ、要求は上のように拒否される。作ると、**認証なしの要求が、そのエンドポイントの `context` に入る。** 内線と同じ `internal` を指定した場合を試す。

```ini

[anonymous]
type=endpoint
context=internal
disallow=all
allow=ulaw
```

[「外線発信と着信」](../trunks/routing.md)で書いた、`internal` コンテキストの、外線発信（`_0XXXXXXX`）がそのまま使える状態である。`mallory` から、`05550123` に電話する。

```console
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 05550123
SIP/2.0 100 Trying
SIP/2.0 200 OK
```

```console
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | head -n 2"
[05550123@internal:1] Dial("PJSIP/anonymous-00000000", "PJSIP/5550123@itsp,8") in new stack
$ bash -c "grep -a 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | head -n 1"
[5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "acme から 5550123、発信者は acme") in new stack
```

認証のない `mallory` の電話が `PJSIP/anonymous` として、`[05550123@internal]` に入り、事業者の `itsp` へ発信された。実際の外線なら、この通話に、料金がかかる。

`anonymous` を作る理由がなければ、作らない。IP 電話の着信を、誰からでも受けたい、という要件があるなら、`context` を、外線へ発信できない専用のコンテキスト（[「ダイヤルプランの落とし穴」](dialplan.md)）にする。

`[anonymous]` を消して、同じ要求を送る。

```console
$ sed -i '/^\[anonymous\]/,$d' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ python3 /usr/local/bin/sip-probe.py INVITE mallory 05550123
SIP/2.0 401 Unauthorized
```

401 で拒否された。

## ACL: 接続元を限る

内線の電話機は決まった場所（社内のネットワーク）から来る。その場所以外からの要求は、パスワードが合っていても、拒否したい。ACL（Access Control List）は、許す接続元のアドレスを決める。PJSIP の ACL は二通りある。

| 種類 | 書き方 | 効く範囲 |
|---|---|---|
| 全体の ACL | `pjsip.conf` に `type=acl` のセクションを書く | PJSIP が受け取るすべての SIP の要求。エンドポイントを決める前に調べる |
| エンドポイントごとの ACL | `acl.conf` に、名前を付けた ACL を書き、エンドポイントの `acl` から名前で指す | そのエンドポイントの要求だけ。エンドポイントを決めたあとに調べる |

### 全体の ACL

最初はわざと、alice の電話機（192.168.50.31）が含まれない範囲だけを許す設定にする。

```ini

[office-only]
type=acl
deny=0.0.0.0/0.0.0.0
permit=10.0.0.0/255.0.0.0
```

`deny` で全体を拒否してから、`permit` で、許す範囲だけを開ける。規則は書いた順に調べられ、あとの規則が先の規則を上書きする。そのため、`deny` を先に、`permit` をあとに書く。

alice の登録はどうなるか。`mallory` からの、存在しないユーザーの要求も、あわせて送る。

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 403 Forbidden
$ bash -c "grep -a -E 'ACL' /var/log/asterisk/messages.log | head -n 2 | cut -c1-170"
[Dec  7 13:47:55] NOTICE[63522] acl.c: SIP ACL: Rejecting '192.168.50.31' due to a failure to pass ACL '(BASELINE)'
[Dec  7 13:47:55] WARNING[63522] res_pjsip_acl.c: Incoming SIP message from 192.168.50.31:5060 did not pass ACL test
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
0
```

`mallory` には、`403 Forbidden` が返った。alice の登録も ACL に拒まれて、`Contact` は作られていない。全体の ACL は、エンドポイントが決まる前に調べるので、存在しないユーザーの要求も、同じ 403 で拒否する。許す範囲を、社内のネットワーク（192.168.50.0/24）にして、もう一度試す。

```console
$ sed -i 's|^permit=10.0.0.0/255.0.0.0|permit=192.168.50.0/255.255.255.0|' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ python3 /usr/local/bin/sip-probe.py OPTIONS nosuchuser nosuchuser
SIP/2.0 401 Unauthorized
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
1
```

alice は登録できた。`mallory` も、社内のネットワークにいるので、ACL は通り、`401` の、これまでの応答に戻った。ACL が守るのは、ネットワークの外からの要求だけで、同じ社内のネットワークにいる攻撃者には、効かない。

### エンドポイントごとの ACL

全体の ACL を外して、alice のエンドポイントだけに、ACL をかける。`acl.conf` に名前（`office`）を付けた ACL を書き、`pjsip.conf` の alice のエンドポイントから指す。

```ini
; /etc/asterisk/acl.conf
[office]
deny=0.0.0.0/0.0.0.0
permit=10.0.0.0/255.0.0.0
```

```console
$ sed -i '0,/^\[alice\](endpoint-internal)/s//[alice](endpoint-internal)\nacl=office/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload acl'
Module 'acl' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

**`type=acl` の `acl` と、エンドポイントの `acl` は、書く場所が違う。** エンドポイントの `acl` に書いた名前は、`pjsip.conf` の `type=acl` ではなく、`acl.conf` の見出しを指す。`pjsip.conf` の `type=acl` のセクション名を書くと、`invalid ACL` の警告が出て、そのエンドポイントの要求はすべて拒否される。

この ACL の範囲も alice の電話機を含まない。

```console
$ bash -c "grep -a 'ACL' /var/log/asterisk/messages.log | head -n 2 | cut -c1-200"
[Dec  7 13:48:16] NOTICE[63517] acl.c: SIP ACL: Rejecting '192.168.50.31' due to a failure to pass ACL 'office'
[Dec  7 13:48:16] NOTICE[63517] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.31:5060' (callid: 473ab4afc47f29b5) - Not match Endpoint ACL
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
0
```

`failure to pass ACL 'office'` と、`Not match Endpoint ACL`（エンドポイントの ACL に合わなかった）が出て、登録は拒まれた。後者は、fail2ban のフィルターが拾う文言である。`acl.conf` の範囲を直す。

```console
$ sed -i 's|^permit=10.0.0.0/255.0.0.0|permit=192.168.50.0/255.255.255.0|' /etc/asterisk/acl.conf
$ asterisk -rx 'module reload acl'
Module 'acl' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ bash -c "asterisk -rx 'pjsip show contacts' | grep -c 'alice/'"
1
```

alice は登録できた。この ACL は alice のエンドポイントだけに効く。`bob` や、存在しないユーザーの要求には、かからない。

## fail2ban: 失敗を繰り返す相手を止める

パスワードを総当たりで試す攻撃は、同じ送信元から、失敗の要求を、繰り返し送ってくる。ログから、そのような送信元を見つけて、ファイアウォールで止める道具が fail2ban で、Asterisk 用のフィルターが最初から付いている。

`mallory` から、存在しないユーザーの要求を、3 回送った。`fail2ban-regex` で、Asterisk のフィルターがログから、何行を失敗として拾うかを確かめる。

```console
$ bash -c "fail2ban-regex /var/log/asterisk/messages.log asterisk | grep -E '^(Failregex|Lines)'"
Failregex: 3 total
Lines: 3 lines, 0 ignored, 3 matched, 0 missed
```

3 行が失敗の要求として拾われた。fail2ban を動かすなら、`jail.local` に、次のような設定を置く。

```ini
[asterisk]
enabled  = true
filter   = asterisk
logpath  = /var/log/asterisk/messages.log
maxretry = 5
findtime = 600
bantime  = 3600
```

`findtime` 秒のあいだに、`maxretry` 回の失敗が同じ送信元から続くと、その送信元を、`bantime` 秒のあいだ、ファイアウォールで止める。この設定で、実際に送信元を止める動作は、動かして確かめていない。確かめたのは、フィルターがログの行を拾うところまでである。

フィルターが拾うのは、`NOTICE` のログである。そのため、`logger.conf` の `messages.log` に、`notice` を出しておく（[「`logger.conf`: ログの出力先と種類」](../logging/logger.md)）。

## 待ち受けているポートを確かめる

PBX が、外に向けて待ち受けているポートは、使っている機能より、多いことがある。1 万番より小さい、UDP のポートを見る（それより大きいポートは、音声の RTP や、一時的な通信に使われる）。

```console
$ ss -lnu 'sport < :10000'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
UNCONN 0      0            0.0.0.0:4520      0.0.0.0:*
UNCONN 0      0            0.0.0.0:4569      0.0.0.0:*
UNCONN 0      0            0.0.0.0:5000      0.0.0.0:*
UNCONN 0      0            0.0.0.0:5060      0.0.0.0:*
```

`make samples` で入れた設定のまま起動すると、SIP の 5060 番のほかに、4520、4569、5000 番の UDP が開いている。DUNDi（`pbx_dundi.so`）、IAX2（`chan_iax2.so`）、UNIStim（`chan_unistim.so`）のモジュールが、既定で読み込まれて、待ち受けている。使わないなら、`modules.conf` で `noload` して、読み込まない（[「モジュール: 機能を足し引きする単位」](../architecture/modules.md)）。

```console
$ grep -E '^noload => ' /etc/asterisk/modules.conf
noload => chan_iax2.so
noload => pbx_dundi.so
noload => chan_unistim.so
```

Asterisk を再起動してから、もう一度、確かめる。

```console
$ ss -lnu 'sport < :10000'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
UNCONN 0      0            0.0.0.0:5060      0.0.0.0:*
```

SIP の 5060 番だけになった。ほかに、AMI（5038）、HTTP（8088、8089）は、既定では待ち受けない。有効にするときは、`127.0.0.1` に限る（[「AMI: TCP で PBX を操作する」](../ami/ami.md)[「ARI を有効にして試す」](../ari/quick-start.md)）。

音声の RTP が使うポートの範囲は、`rtp.conf` で決まる。ファイアウォールを開けるとき、この範囲に合わせる。

```console
$ bash -c "asterisk -rx 'rtp show settings' | grep 'Port'"
  Port start:      10000
  Port end:        20000
```

## そのほか

- パスワードを、推測できないものにする。`1234` や、内線の番号と同じパスワードは、総当たりで、すぐに破られる。16 文字以上の、ランダムな文字列を使う。
- Asterisk を、更新する。脆弱性の情報は `asterisk/asterisk` の GitHub の Security Advisories に公開される。LTS の系列は、修正が更新として配られる（[「リリースの系列とバージョンの選び方」](../architecture/versions.md)）。
- PBX と、外の世界の間に、ファイアウォールを置く。SIP と RTP は事業者や、使う拠点のアドレスにだけ、開ける。

動かしていないもの: fail2ban による、実際の送信元の遮断。
