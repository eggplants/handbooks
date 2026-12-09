# 登録型のトランク

事業者から、サーバーのアドレス、アカウント名、パスワードを渡された。PBX がそのサーバーへ登録して、番号への着信を受け、外へも発信できるようにする。

## 事業者の側

事業者の役の `itsp` には PBX からの登録を受ける `endpoint` を用意してある。アカウント名は `acme`、パスワードは `trunk-pass` である。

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
auth=acme
aors=acme

[acme]
type=auth
auth_type=userpass
username=acme
password=trunk-pass

[acme]
type=aor
max_contacts=1
remove_existing=yes
```

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(acme から ${EXTEN}、発信者は ${CALLERID(num)})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

## PBX の側

PBX の `pjsip.conf` に、トランクを表す五つのオブジェクトを足す。

```ini

[itsp]
type=registration
outbound_auth=itsp-auth
server_uri=sip:192.168.50.20
client_uri=sip:acme@192.168.50.20
retry_interval=30

[itsp-auth]
type=auth
auth_type=userpass
username=acme
password=trunk-pass

[itsp]
type=aor
contact=sip:192.168.50.20

[itsp]
type=endpoint
transport=transport-udp
context=from-itsp
from_user=acme
disallow=all
allow=ulaw
outbound_auth=itsp-auth
aors=itsp

[itsp]
type=identify
endpoint=itsp
match=192.168.50.20
```

| オブジェクト | 役割 |
|---|---|
| `registration` | 事業者のサーバーへの登録。`server_uri` は登録先、`client_uri` は登録する自分の居場所（アカウント名を含む） |
| `auth`（`itsp-auth`） | 事業者に示すアカウント名とパスワード。電話機の `auth` と違い、**こちらが認証される側**で、`endpoint` の `outbound_auth` から参照する |
| `aor` | 事業者のサーバーの居場所。電話機の `aor` と違い、`contact` に固定の URI を書く |
| `endpoint` | トランクの振る舞い。`context` は、事業者からの着信を処理するコンテキスト |
| `identify` | 事業者から来た通話を、どの `endpoint` のものとして扱うかを、送信元の IP アドレスで決める |

電話機の設定との違いが二つある。電話機は、電話機が `auth` を持ち、Asterisk に認証される。トランクは、PBX が事業者に認証されるので、`outbound_auth` を使う。もう一つは、`identify` である。事業者からの着信には、`From` に自分の内線のようなユーザー名がないので、送信元の IP アドレスで `endpoint` を特定する。

設定を反映すると、登録が始まる。

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp/sip:192.168.50.20                                  itsp-auth                   Unregistered      (exp. 4s)

Objects found: 1
```

```console
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp/sip:192.168.50.20                                  itsp-auth                   Registered        (exp. 3579s)

Objects found: 1
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  acme/sip:s@192.168.50.10:5060                  191607e23c NonQual        -nan

Objects found: 1
```

反映の直後は `Unregistered` と出る。登録は設定の反映のあとに非同期で行われるので、しばらく待つ。この環境では 10 秒ほどで `Registered` になった。事業者の側には、PBX の居場所が Contact として記録されている。Contact のユーザー部（`s`）は、PBX が登録のときに名乗った既定の名前で、`registration` の `contact_user` で変えられる。

## 事業者に自分の名前を示す

**`from_user` を書かないと、発信が事業者に拒否される。** `endpoint` に書いていない場合、Asterisk は発信した内線の名前（alice）を `From` に入れる。事業者は `From` のユーザー名でアカウントを探すので、`alice` というアカウントを見つけられず、`No matching endpoint found` と言って拒否する。`from_user=acme` で、アカウント名を `From` に書くようにする。

## ウィザードで書く

`pjsip_wizard.conf` の `type=wizard` を使うと、ここまでの五つのオブジェクトを、一つのセクションで作れる。

```ini

; /etc/asterisk/pjsip_wizard.conf に足す
[itsp]
type=wizard
transport=transport-udp
sends_auth=yes
sends_registrations=yes
remote_hosts=192.168.50.20
outbound_auth/username=acme
outbound_auth/password=trunk-pass
endpoint/context=from-itsp
endpoint/from_user=acme
endpoint/disallow=all
endpoint/allow=ulaw
```

`sends_auth` は `outbound_auth` を、`sends_registrations` は `registration` を作る。`remote_hosts` に事業者のホストを書くと、`aor` の Contact と `identify` の `match` が、同じホストから作られる。複数のホストを書けば、それぞれに `registration` ができる。

ここでは、手で書いたオブジェクトを、ウィザードで置き換える。同じ名前の `itsp` を二重に作らないよう、手で書いた五つを消す。

```console
$ sed -i '/^\[itsp\]$/,$d' /etc/asterisk/pjsip.conf
$ tail -n 4 /etc/asterisk/pjsip.conf
auth_type=userpass
username=bob
password=bob-pass
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'module reload res_pjsip_config_wizard.so'
Module 'res_pjsip_config_wizard.so' reloaded successfully.
```

```console
$ asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 itsp-reg-0/sip:192.168.50.20                            itsp-oauth                  Registered        (exp. 3585s)

Objects found: 1
$ asterisk -rx 'pjsip show identifies'

 Identify:  <Identify/Endpoint...........................................................>
      Match:  <criteria...........................>
==========================================================================================

 Identify:  itsp-identify/itsp
      Match: 192.168.50.20/32


Objects found: 1
```

ウィザードは `itsp-reg-0`（登録）、`itsp-oauth`（認証）、`itsp-identify`（識別）のように、セクション名に接尾辞を付けてオブジェクトを作る。登録が成功し、`identify` が事業者の IP アドレスを指している。
