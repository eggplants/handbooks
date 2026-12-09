# Managing queue members

An agent wants to start taking calls on arriving at work and to step out for the lunch break. You want to add and remove members on the spot, without rewriting `queues.conf`.

## Dynamic members

In contrast to static members (`member =>` in `queues.conf`), members that are added and removed while Asterisk runs are called dynamic members. You operate on them with the `queue` commands of the CLI or with dialplan applications.

| Operation | CLI | Dialplan |
|---|---|---|
| Add | `queue add member <interface> to <queue>` | `AddQueueMember(queue,interface)` |
| Remove | `queue remove member <interface> from <queue>` | `RemoveQueueMember(queue,interface)` |
| Pause | `queue pause member <interface> queue <queue> reason <reason>` | `PauseQueueMember(queue,interface,,reason)` |
| Unpause | `queue unpause member <interface> queue <queue>` | `UnpauseQueueMember(queue,interface)` |

First, delete the static members from `queues.conf` to make a queue that takes calls with dynamic members, and register the phones again.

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

Both bob and carol joined as `(dynamic)` members. `penalty 1` was given to carol.

## Pausing

While away from the desk, a member can stay in the queue and just not be rung for a time (a pause). If you give a reason, the records later show why the member was paused.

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

`(paused:lunch was 0 secs ago)` appears. While paused, bob gets no calls. After the unpause, the phone rings again.

## Setting priorities with penalties

`penalty` is the priority of a member. The smaller it is, the earlier the member is rung. With `bob` at 0 and `carol` at 1, the members rung together are only the free ones with the lower penalty.

```console
$ asterisk -rx 'core show channels' | grep -E 'bob|carol'
PJSIP/bob-00000001                                               600@internal:1                   Ringing AppQueue((Outgoing Line))
```

Only bob is rung, and carol is not. **A member with a higher penalty is rung only when all the members with a lower penalty are unusable (busy, paused, or without a phone).** The call does not pass to carol just because bob does not answer. To check, put bob's phone in the unregistered state.

```console
$ asterisk -rx 'queue show support' | head -n 4
support has 1 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:1, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (dynamic) (Unavailable) has taken no calls yet (login was 13 secs ago)
      PJSIP/carol with penalty 1 (ringinuse enabled) (dynamic) (Ringing) has taken no calls yet (login was 13 secs ago)
$ asterisk -rx 'core show channels' | grep -E 'bob|carol'
PJSIP/carol-00000003                                             600@internal:1                   Ringing AppQueue((Outgoing Line))
```

Because bob became `Unavailable`, the call rang carol. Penalties are used to separate the regular agents (penalty 0) from their backup (penalty 1).

## Joining and leaving from the dialplan

Create numbers that agents call from their own phones to start and stop taking calls.

```ini
; An example layout (not run)
exten => *45,1,AddQueueMember(support,PJSIP/${CALLERID(num)})
 same => n,Playback(agent-loginok)
 same => n,Hangup()
exten => *46,1,RemoveQueueMember(support,PJSIP/${CALLERID(num)})
 same => n,Playback(agent-loggedoff)
 same => n,Hangup()
```

Design things so that `${CALLERID(num)}` matches the name of the `endpoint` of the phone. In this environment the caller ID is a name such as `alice`, so it can be used directly. With `persistentmembers=yes`, a member who has joined remains even after Asterisk restarts.
