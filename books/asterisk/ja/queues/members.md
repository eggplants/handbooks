# キューメンバーの管理

担当者は出勤すれば受付に入り、昼休みには外れたい。メンバーは `queues.conf` を書き換えずに、その場で出し入れしたい。

## 動的なメンバー

静的なメンバー（`queues.conf` の `member =>`）に対して、実行中に出し入れするメンバーを、動的メンバーと呼ぶ。CLI の `queue` コマンドか、ダイヤルプランのアプリケーションで操作する。

| 操作 | CLI | ダイヤルプラン |
|---|---|---|
| 追加 | `queue add member <インターフェース> to <キュー>` | `AddQueueMember(キュー,インターフェース)` |
| 削除 | `queue remove member <インターフェース> from <キュー>` | `RemoveQueueMember(キュー,インターフェース)` |
| 一時停止 | `queue pause member <インターフェース> queue <キュー> reason <理由>` | `PauseQueueMember(キュー,インターフェース,,理由)` |
| 再開 | `queue unpause member <インターフェース> queue <キュー>` | `UnpauseQueueMember(キュー,インターフェース)` |

まず、静的なメンバーを `queues.conf` から消し、動的メンバーで受け付けるキューにして、電話機を登録し直す。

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
```

```console
$ asterisk -rx 'queue add member PJSIP/bob to support'
Added interface 'PJSIP/bob' to queue 'support'
$ asterisk -rx 'queue add member PJSIP/carol to support penalty 1'
Added interface 'PJSIP/carol' to queue 'support'
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (dynamic) (Not in use) has taken no calls yet (login was 0 secs ago)
      PJSIP/carol with penalty 1 (ringinuse enabled) (dynamic) (Not in use) has taken no calls yet (login was 0 secs ago)
   No Callers
```

bob と carol が `(dynamic)`（動的）メンバーとして入った。carol には `penalty 1`（ペナルティ 1）を付けた。

## 一時停止

席を外す間は、メンバーから外さずに、一時的に鳴らさないようにする（一時停止）。理由を付けると、あとで記録から、何で止めたかが分かる。

```console
$ asterisk -rx 'queue pause member PJSIP/bob queue support reason lunch'
paused interface 'PJSIP/bob' in queue 'support' for reason 'lunch'
$ asterisk -rx 'queue show support' | head -n 4
support has 0 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (dynamic) (paused:lunch was 0 secs ago) (Not in use) has taken no calls yet (login was 0 secs ago)
      PJSIP/carol with penalty 1 (ringinuse enabled) (dynamic) (Not in use) has taken no calls yet (login was 0 secs ago)
$ asterisk -rx 'queue unpause member PJSIP/bob queue support'
unpaused interface 'PJSIP/bob' in queue 'support'
```

`(paused:lunch was 0 secs ago)` と出る。一時停止のあいだ、bob には電話が鳴らない。再開すると、また鳴る。

## ペナルティで優先順位をつける

`penalty` は、メンバーの優先順位で、小さいほど先に鳴る。`bob` を 0、`carol` を 1 にしたとき、同時に鳴らすのは、ペナルティの低い、空いているメンバーだけである。

```console
$ asterisk -rx 'core show channels' | grep -E 'bob|carol'
PJSIP/bob-00000001                                               600@internal:1                   Ringing AppQueue((Outgoing Line))
```

bob だけが鳴り、carol は鳴らない。**ペナルティの高いメンバーは、低いメンバーが全員使えない（話し中、一時停止、電話機が不在）ときにだけ、鳴る。** bob が出ないだけで、carol に回らない。bob の電話機が登録されていない状態にして確かめる。

```console
$ asterisk -rx 'queue show support' | head -n 4
support has 1 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:1, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (dynamic) (Unavailable) has taken no calls yet (login was 13 secs ago)
      PJSIP/carol with penalty 1 (ringinuse enabled) (dynamic) (Ringing) has taken no calls yet (login was 13 secs ago)
$ asterisk -rx 'core show channels' | grep -E 'bob|carol'
PJSIP/carol-00000003                                             600@internal:1                   Ringing AppQueue((Outgoing Line))
```

bob が `Unavailable` になったので、carol に電話が鳴った。ペナルティは通常の担当者（ペナルティ 0）と、その応援（ペナルティ 1）を分けるために使う。

## 出入りをダイヤルプランで行う

担当者が自分の電話から、受付に入ったり、出たりする番号を作る。

```ini
; 構成の例（実行していない）
exten => *45,1,AddQueueMember(support,PJSIP/${CALLERID(num)})
 same => n,Playback(agent-loginok)
 same => n,Hangup()
exten => *46,1,RemoveQueueMember(support,PJSIP/${CALLERID(num)})
 same => n,Playback(agent-loggedoff)
 same => n,Hangup()
```

`${CALLERID(num)}` が、電話機の `endpoint` の名前と一致するように設計する。この環境では、発信者番号が `alice` のように名前になっているので、そのまま使える。`persistentmembers=yes` なら、受付に入ったメンバーは Asterisk を再起動しても、残る。
