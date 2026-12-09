# Tuning a queue

The number of agents has grown, and you now have to decide the order in which they are rung, how long callers wait, and where callers go when they have waited too long.

## Strategy: who is rung

`strategy` decides which of several usable members is rung.

| Strategy | Behavior |
|---|---|
| `ringall` | Ring all usable members at once |
| `leastrecent` | Ring the member for whom the most time has passed since their last call |
| `fewestcalls` | Ring the member who has taken the fewest calls |
| `random` | Choose at random |
| `rrmemory` | Ring the members in turn (round robin), starting where the last call left off |
| `linear` | Ring in the order written in `queues.conf` |
| `wrandom` | Choose at random, weighted by penalty |

`ringall`, which rings the phones of all the agents at once, is easy to understand in a small team. As the team grows, `leastrecent`, `rrmemory`, and `fewestcalls`, which ring one member at a time in turn, share the load more fairly.

## Waiting time and waiting too long

The last argument of `Queue()` is the maximum number of seconds a caller waits in the queue. When it passes, `${QUEUESTATUS}` becomes `TIMEOUT` and the dialplan goes on to the next line. In the next example, that line checks for `TIMEOUT` and jumps to a branch that plays a prompt and hangs up.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
 same => n,Queue(support,t,,,10)
 same => n,GotoIf($["${QUEUESTATUS}" = "TIMEOUT"]?timeout)
 same => n,Hangup()
 same => n(timeout),Playback(vm-goodbye)
 same => n,Hangup()
```

```console
$ grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/("PJSIP[^"]*", /(/; s/ in new stack//'
[600@internal:1] Answer("")
[600@internal:2] Queue("support,t,,,10")
[600@internal:3] GotoIf("1?timeout")
[600@internal:5] Playback("vm-goodbye")
[600@internal:6] Hangup("")
```

With nobody answering, `Queue()` ended after 10 seconds, and execution went to the `TIMEOUT` branch (`vm-goodbye`). In this branch you write what to do with callers who have waited too long, such as sending them to another desk, or playing a prompt and hanging up. The other values of `QUEUESTATUS` are `FULL` (`maxlen` was reached), `JOINEMPTY` (there are no members), `LEAVEEMPTY` (the members went away while the caller waited), `JOINUNAVAIL` and `LEAVEUNAVAIL` (the members were unusable, and the caller could not enter or left), `CONTINUE`, and `WITHDRAW` (`core show application Queue` has the list).

## Announcements while waiting

Some settings tell waiting callers their position or the waiting time at regular intervals.

| Option | Meaning |
|---|---|
| `announce-frequency` | The interval, in seconds, for announcing the position and the waiting time. 0 means no announcements |
| `announce-holdtime` | Whether to announce the estimated waiting time (`yes`, `no`, `once`) |
| `announce-position` | Whether to announce the position ("You are third in line") |
| `periodic-announce` | The sound file of an announcement played periodically |
| `periodic-announce-frequency` | The interval of that announcement |
| `musiconhold` | The class of music on hold played while waiting |

The wording of the announcements is assembled from the sounds of each language (`queue-thereare`, `queue-callswaiting`, and so on). Look in the `ja` directory to check whether the Japanese sound package has them.

## Queue rules: `queuerules.conf`

In `queuerules.conf` you can write rules that widen the range of members (ringing members with higher penalties too) the longer a caller waits. `QUEUE_RAISE_PENALTY`, passed to `Queue()`, and `penaltychange` widen the set of members to ring as time passes. This is configuration for complex operations, and it was not verified by running it.

## Writing members as `Local` channels

Instead of the `endpoint` of a phone (`PJSIP/bob`), a member can be written as `Local/100@internal`. The dialplan can then put processing (logging, a check of the time of day, ringing several phones at once) before and after the member's phone rings ([`Local` channels: split one call into two](../dialplan-advanced/local-channels.md)). The state of the phone beyond the `Local` channel does not come through as the state of the member, so add a hint to watch the state, as in `member => Local/100@internal,0,Bob,hint:100@internal` ([Hints and extension states](../device-states/hints.md)).
