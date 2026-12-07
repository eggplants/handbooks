# 最初のキュー

サポートの電話を、bob と carol で受けたい。二人の電話を同時に鳴らし、先に出たほうがつなぐ。

## `queues.conf` を書く

```ini
; /etc/asterisk/queues.conf
[general]
persistentmembers=yes

[support]
strategy=ringall
timeout=8
retry=2
wrapuptime=3
maxlen=5
member => PJSIP/bob
member => PJSIP/carol
```

| 項目 | 内容 |
|---|---|
| `[general]` の `persistentmembers` | 動的に追加したメンバーを、AstDB に覚えて、再起動のあとも残す |
| `[support]` | キューの名前。ダイヤルプランの `Queue()` で指定する |
| `strategy` | メンバーの鳴らし方。`ringall` は、空いているメンバーすべてを同時に鳴らす |
| `timeout` | メンバーの電話を鳴らし続ける秒数。出なければ、次の試行へ進む |
| `retry` | 全員が出なかったとき、次に鳴らすまで待つ秒数 |
| `wrapuptime` | 通話が終わったあと、同じメンバーに次の電話を鳴らすまでの休み（秒） |
| `maxlen` | 待ち行列に並べる人数の上限。0 は無制限 |
| `member` | 静的なメンバー。`インターフェース,ペナルティ,表示名` の形で書く |

## ダイヤルプランから使う

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Queue(support,t,,,30)
 same => n,NoOp(QUEUESTATUS=${QUEUESTATUS})
 same => n,Hangup()
```

`Queue(キューの名前,オプション,URL,アナウンスの上書き,待つ秒数)` で、キューに入る。オプション `t` はかけられたメンバーに、通話を転送する権限を与える。最後の引数（30）はキューで待つ上限の秒数で、過ぎると `Queue()` が終わって、次の行へ進む。終わった理由は `${QUEUESTATUS}` に入る。

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 10 secs ago)
      PJSIP/carol (ringinuse enabled) (Not in use) has taken no calls yet (login was 10 secs ago)
   No Callers
```

`queue show` は、キューの設定の要約と、メンバー、待っている人を出す。メンバーは二人とも `Not in use`（使われていない）で、電話をかけられる状態である。

## 電話をかける

alice が `600` に電話する。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             600@internal:2                   Up      Queue(support,t,,,30)
PJSIP/bob-00000002                                               600@internal:1                   Ringing AppQueue((Outgoing Line))
PJSIP/carol-00000001                                             600@internal:1                   Ringing AppQueue((Outgoing Line))
3 active channels
1 active call
1 call processed
```

bob と carol の電話が同時に鳴っている。carol が出る。

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (3s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 16 secs ago)
      PJSIP/carol (ringinuse enabled) (in call) (In use) has taken no calls yet (login was 16 secs ago)
   No Callers
```

carol が `in call`（通話中）、`In use` になり、bob には鳴り止んだ。alice が切ると、通話が終わる。

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (3s holdtime, 3s talktime), W:0, C:1, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 20 secs ago)
      PJSIP/carol (ringinuse enabled) (Not in use) has taken 1 calls (last was 4 secs ago) (login was 20 secs ago)
   No Callers
```

carol のところに `has taken 1 calls`（1 件の電話を受けた）と記録された。

## メンバーが誰もいないとき

担当者が全員不在のとき、かけてきた人は誰も出ないキューで待たされる。既定では、メンバーがいなくても、キューに入れる（`joinempty=yes`）。入らせたくなければ、`joinempty` に、「メンバーが使えない」とみなす条件を挙げる。

```console
$ sed -i 's/^maxlen=5/maxlen=5\njoinempty=unavailable,invalid/' /etc/asterisk/queues.conf
$ asterisk -rx 'module reload app_queue.so'
Module 'app_queue.so' reloaded successfully.
$ asterisk -rx 'queue show support' | head -n 4
support has 0 calls (max 5) in 'ringall' strategy (3s holdtime, 3s talktime), W:0, C:1, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Unavailable) has taken no calls yet (login was 0 secs ago)
      PJSIP/carol (ringinuse enabled) (Unavailable) has taken 1 calls (last was 8 secs ago) (login was 0 secs ago)
```

二人とも `Unavailable`（電話機が登録されていない）になった。この状態で電話をかける。

```console
$ bash -c "grep -E 'Queue|NoOp' /var/log/asterisk/full | sed 's/.*Executing //' | cut -c1-120"
[600@internal:2] Queue("PJSIP/alice-00000003", "support,t,,,30") in new stack
[600@internal:3] NoOp("PJSIP/alice-00000003", "QUEUESTATUS=JOINEMPTY") in new stack
```

`Queue()` はすぐに終わり、`QUEUESTATUS=JOINEMPTY` になった。ダイヤルプランの次の行で、留守番電話へ回す、別の番号へ転送する、案内を流す、といった処理を書ける。**`joinempty=no` は、「メンバーがいないときは入らない」という意味では動かない。** `no` と書いても、全員が `Unavailable` のキューに入れてしまった。`joinempty` には、`unavailable`、`paused`、`inuse` のような、メンバーを「使えない」と判断する条件を、カンマで並べる。
