# The first queue

You want bob and carol to take the support calls. Both phones ring at once, and whoever answers first gets the call.

## Writing `queues.conf`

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

| Option | Meaning |
|---|---|
| `persistentmembers` in `[general]` | Remember dynamically added members in AstDB so that they remain after a restart |
| `[support]` | The name of the queue. You specify it in `Queue()` in the dialplan |
| `strategy` | How members are rung. `ringall` rings all free members at once |
| `timeout` | The number of seconds to keep ringing a member's phone. If there is no answer, the queue goes on to the next attempt |
| `retry` | The number of seconds to wait before ringing again when nobody answered |
| `wrapuptime` | The rest, in seconds, after a call ends before the same member is rung for the next call |
| `maxlen` | The maximum number of callers waiting in the queue. 0 means unlimited |
| `member` | A static member. Written in the form `interface,penalty,display-name` |

## Using it from the dialplan

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Queue(support,t,,,30)
 same => n,NoOp(QUEUESTATUS=${QUEUESTATUS})
 same => n,Hangup()
```

`Queue(queue,options,URL,announce-override,timeout)` puts the caller in the queue. The option `t` gives the called member permission to transfer the call. The last argument (30) is the maximum number of seconds to wait in the queue. When it passes, `Queue()` ends and the dialplan goes on to the next line. The reason it ended is put in `${QUEUESTATUS}`.

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (0s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 10 secs ago)
      PJSIP/carol (ringinuse enabled) (Not in use) has taken no calls yet (login was 10 secs ago)
   No Callers
```

`queue show` prints a summary of the queue settings, the members, and the callers waiting. Both members are `Not in use` and can be called.

## Placing a call

From alice's phone, call `600`.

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

The phones of bob and carol are ringing at the same time. Then carol answers.

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (3s holdtime, 0s talktime), W:0, C:0, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 16 secs ago)
      PJSIP/carol (ringinuse enabled) (in call) (In use) has taken no calls yet (login was 16 secs ago)
   No Callers
```

The state of carol became `in call` and `In use`, and bob's phone stopped ringing. When alice hangs up, the call ends.

```console
$ asterisk -rx 'queue show support'
support has 0 calls (max 5) in 'ringall' strategy (3s holdtime, 3s talktime), W:0, C:1, A:0, SL:0.0%, SL2:0.0% within 0s
   Members:
      PJSIP/bob (ringinuse enabled) (Not in use) has taken no calls yet (login was 20 secs ago)
      PJSIP/carol (ringinuse enabled) (Not in use) has taken 1 calls (last was 4 secs ago) (login was 20 secs ago)
   No Callers
```

`has taken 1 calls` is now recorded for carol.

## When there are no members

When all the agents are away, a caller is left waiting in a queue where nobody answers. By default, a caller can enter the queue even when it has no members (`joinempty=yes`). To keep callers out, list in `joinempty` the conditions under which a member counts as "unavailable".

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

Both members are now `Unavailable` (their phones are not registered). Place a call in this state.

```console
$ bash -c "grep -E 'Queue|NoOp' /var/log/asterisk/full | sed 's/.*Executing //' | cut -c1-120"
[600@internal:2] Queue("PJSIP/alice-00000003", "support,t,,,30") in new stack
[600@internal:3] NoOp("PJSIP/alice-00000003", "QUEUESTATUS=JOINEMPTY") in new stack
```

`Queue()` ended at once, with `QUEUESTATUS=JOINEMPTY`. On the next line of the dialplan you can send the call to voicemail, forward it to another number, play a prompt, and so on. **`joinempty=no` does not work in the sense of "do not enter when there are no members".** Even with `no`, the caller got into a queue whose members were all `Unavailable`. In `joinempty`, list the conditions that judge a member "unusable", such as `unavailable`, `paused`, and `inuse`, separated by commas.
