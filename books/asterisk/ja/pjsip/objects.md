# エンドポイント、AOR、認証: 内線を表す三つの設定

内線を一つ作るのに、`pjsip.conf` のセクションがなぜ三つも要るのか。一つにまとめられそうに見えるが、三つに分けてあるのは、役割が違うからである。

## 内線を作る設定

alice と bob の内線を作る `pjsip.conf` を示す。

```ini
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[alice]
type=endpoint
context=internal
disallow=all
allow=ulaw
auth=alice
aors=alice

[alice]
type=auth
auth_type=userpass
username=alice
password=alice-pass

[alice]
type=aor
max_contacts=1

[bob]
type=endpoint
context=internal
disallow=all
allow=ulaw
auth=bob
aors=bob

[bob]
type=auth
auth_type=userpass
username=bob
password=bob-pass

[bob]
type=aor
max_contacts=1
```

`[alice]` が三回出てくる。同じ名前のセクションは、`type` が違えば別のオブジェクトである。名前をそろえておくと、`endpoint` の `auth` と `aors` に自分と同じ名前を書けばよい。

| `type` | 役割 |
|---|---|
| `transport` | 待ち受ける方法。ここでは UDP の全アドレスで待ち受ける。ポートは書かなければ 5060 になる |
| `endpoint` | 内線の振る舞い。かかってきた電話をどのダイヤルプランのコンテキストへ入れるか、使う音声コーデックは何か、を決める |
| `auth` | 認証の情報。ユーザー名とパスワード |
| `aor` | 登録された居場所（Contact）の入れ物 |

![endpoint が、認証の auth、居場所の aor、ダイヤルプランの context を名前で参照している図](../images/pjsip-objects.svg)

`endpoint` が中心で、`auth` と `aors` に名前を書くことで、認証と居場所を結びつける。`context=internal` は、alice の電話機からかかってきた電話を、ダイヤルプランの `[internal]` から処理するという意味である。

### 項目の意味

| 項目 | 内容 |
|---|---|
| `context` | かかってきた電話を入れるダイヤルプランのコンテキスト。書かなければ `default` になる |
| `disallow=all`、`allow=ulaw` | 使ってよいコーデックを、いったん全部禁止してから、`ulaw`（G.711 µ-law）だけを許可する。[「コーデックの選択」](codecs.md)で扱う |
| `auth` | 検証に使う `auth` の名前。**`auth` を書かない `endpoint` は、検証なしで接続を許す。** 公開されたネットワークでは、この書き忘れが不正利用の入口になる |
| `aors` | 居場所を探す `aor` の名前 |
| `max_contacts` | `aor` に登録できる Contact の数。登録による居場所の追加だけを制限する |

## 設定を反映して確かめる

設定ファイルを書いたら、Asterisk に読み込ませる。PJSIP の設定だけなら `module reload res_pjsip.so` で足りる。

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoints'

 Endpoint:  <Endpoint/CID.....................................>  <State.....>  <Channels.>
    I/OAuth:  <AuthId/UserName...........................................................>
        Aor:  <Aor............................................>  <MaxContact>
      Contact:  <Aor/ContactUri..........................> <Hash....> <Status> <RTT(ms)..>
  Transport:  <TransportId........>  <Type>  <cos>  <tos>  <BindAddress..................>
   Identify:  <Identify/Endpoint.........................................................>
        Match:  <criteria.........................>
    Channel:  <ChannelId......................................>  <State.....>  <Time.....>
        Exten: <DialedExten...........>  CLCID: <ConnectedLineCID.......>
==========================================================================================

 Endpoint:  alice                                                Unavailable   0 of inf
     InAuth:  alice/alice
        Aor:  alice                                              1

 Endpoint:  bob                                                  Unavailable   0 of inf
     InAuth:  bob/bob
        Aor:  bob                                                1


Objects found: 2
```

この時点で `alice` と `bob` が `Unavailable` と表示されるのは正常である。電話機がまだ登録していないので、Asterisk は二人の居場所を知らない。`Unavailable` は、`aor` に居場所が一つもないことを意味する。

`endpoint` の全項目は `pjsip show endpoint alice` で見られる。このビルドでは 139 項目が出るので、気になる項目だけを選ぶ。

```console
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ (allow|auth|aors|context|direct_media|dtmf_mode|rtp_symmetric|force_rport) '
 allow                              : (ulaw)
 aors                               : alice
 auth                               : alice
 context                            : internal
 direct_media                       : true
 dtmf_mode                          : rfc4733
 force_rport                        : true
 rtp_symmetric                      : false
```

出力の `direct_media : true` は、条件が合えば、音声を電話機どうしで直接やり取りさせるという意味で、既定で有効である。[「最初の通話」](first-call.md)で、これが通話にどう現れるかを見る。
