# テンプレートで設定をまとめる

内線が二台のうちは、`endpoint`、`auth`、`aor` を一台ずつ書いても苦にならない。十台、五十台になると、ほとんど同じ二十数行を、名前とパスワードだけ変えて繰り返すことになる。書き間違いも増える。`pjsip.conf` には、共通の部分を一度だけ書くテンプレートと、内線一台を一つのセクションで作るウィザードがある。

## `(!)`: テンプレートを作る

セクション名のあとに `(!)` を付けると、そのセクションはテンプレートになる。テンプレートは、それ自体はオブジェクトにならず、ほかのセクションが `(テンプレート名)` で引き継ぐ元になる。

```ini
; /etc/asterisk/pjsip.conf
[transport-udp]
type=transport
protocol=udp
bind=0.0.0.0

[endpoint-internal](!)
type=endpoint
context=internal
disallow=all
allow=ulaw

[aor-phone](!)
type=aor
max_contacts=1
qualify_frequency=30

[alice](endpoint-internal)
auth=alice
aors=alice

[alice](aor-phone)

[alice]
type=auth
auth_type=userpass
username=alice
password=alice-pass

[bob](endpoint-internal)
auth=bob
aors=bob

[bob](aor-phone)

[bob]
type=auth
auth_type=userpass
username=bob
password=bob-pass
```

`[endpoint-internal](!)` には内線に共通の項目（コンテキスト、コーデック）をまとめた。`[alice](endpoint-internal)` は、その項目を引き継いだうえで、alice だけの項目（`auth`、`aors`）を足す。`type` もテンプレートから引き継ぐので、`[alice]` のセクションに `type=endpoint` を書く必要はない。`auth` だけは、共通にできる項目がないので、テンプレートを使わない。

引き継ぎの結果は書き下したときと同じである。

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoint alice' | grep -E '^ (allow|auth|aors|context) '
 allow                              : (ulaw)
 aors                               : alice
 auth                               : alice
 context                            : internal
$ asterisk -rx 'pjsip show aor alice' | grep -E '^ (max_contacts|qualify_frequency) '
 max_contacts         : 1
 qualify_frequency    : 30
```

## `type=wizard`: 内線を一つのセクションで作る

`type=wizard` は、`endpoint`、`aor`、`auth` を一つのセクションから作る。作られるオブジェクトの項目は、`endpoint/`、`aor/`、`inbound_auth/` のような接頭辞を付けて書く。ウィザードの設定は `pjsip_wizard.conf` に書く。

```ini
; /etc/asterisk/pjsip_wizard.conf
[carol]
type=wizard
transport=transport-udp
accepts_auth=yes
accepts_registrations=yes
has_hint=yes
hint_context=internal
hint_exten=300
hint_application=Dial(PJSIP/carol)
inbound_auth/username=carol
inbound_auth/password=carol-pass
aor/max_contacts=1
aor/qualify_frequency=30
endpoint/context=internal
endpoint/disallow=all
endpoint/allow=ulaw
```

最初の 8 項目（`type` から `hint_application` まで）がウィザード自身の項目で、`accepts_auth=yes` は認証のオブジェクトを、`accepts_registrations=yes` は電話機の登録を受ける `aor` を作る。それ以外は接頭辞のオブジェクトへそのまま渡される。`has_hint=yes` は、さらに、内線の状態を表すヒント（device state の章で扱う）と、`hint_exten` に番号がダイヤルされたときに実行するアプリケーションを、ダイヤルプランに作る。

```console
$ asterisk -rx 'module reload res_pjsip_config_wizard.so'
Module 'res_pjsip_config_wizard.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoints' | grep -E '^ Endpoint:'
 Endpoint:  <Endpoint/CID.....................................>  <State.....>  <Channels.>
 Endpoint:  alice                                                Unavailable   0 of inf
 Endpoint:  bob                                                  Unavailable   0 of inf
 Endpoint:  carol                                                Unavailable   0 of inf
$ asterisk -rx 'dialplan show 300@internal'
[ Context 'internal' created by 'pbx_config' ]
  '300' =>          hint: PJSIP/carol                             [res_pjsip_config_wizard]
                    1. Dial(PJSIP/carol)                          [res_pjsip_config_wizard]

-= 1 extension (2 priorities) in 1 context. =-
```

`carol` の内線ができ、`internal` コンテキストに `300` も加わった。`extensions.conf` に `exten => 300,...` を書いていないのに、番号が割り当てられている。

ウィザードは、電話機が受け取る側の内線（`accepts_*`）のほかに、外線の事業者へ送る側（`sends_auth`、`sends_registrations`、`remote_hosts`）の設定も作れる。外線のウィザードは[「登録型のトランク」](../trunks/registration.md)で使う。

## 引き継いだ項目を上書きする

子のセクションに、引き継いだ項目と同じ名前の項目を書くと、値が変わる。ただし、変わり方は項目によって違う。確かめるために、テンプレート `endpoint-base` から三つの内線を作る。

```ini
[endpoint-base](!)
type=endpoint
disallow=all
allow=ulaw
context=internal

[endpoint-wide](!,endpoint-base)
allow=alaw
context=wide

[demo-wide](endpoint-wide)
auth=demo
aors=demo

[demo-add](endpoint-base)
context=other
allow=g722
auth=demo
aors=demo

[demo-replace](endpoint-base)
disallow=all
allow=g722
auth=demo
aors=demo
```

```console
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show endpoint demo-wide' | grep -E '^ (allow|context) '
 allow                              : (ulaw|alaw)
 context                            : wide
$ asterisk -rx 'pjsip show endpoint demo-add' | grep -E '^ (allow|context) '
 allow                              : (ulaw|g722)
 context                            : other
$ asterisk -rx 'pjsip show endpoint demo-replace' | grep -E '^ (allow|context) '
 allow                              : (g722)
 context                            : internal
```

`context` のように値が一つの項目は、子の値に置き換わる（`demo-add` は `other`）。**`allow` のように何度も書ける項目は、置き換わらずに追加される。** `demo-add` の `allow` は、引き継いだ `ulaw` に `g722` が加わった `(ulaw|g722)` になる。引き継いだコーデックを捨てて置き換えるには、子で `disallow=all` を書いてから `allow` を書く（`demo-replace`）。テンプレートが別のテンプレートを引き継ぐには、`[endpoint-wide](!,endpoint-base)` のように、`!` のあとに引き継ぎ元を並べる。この例では、`context` が子の `wide` で上書きされ、`allow` に `alaw` が加わっている（`demo-wide`）。
