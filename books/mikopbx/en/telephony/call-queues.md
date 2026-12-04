# Call queues: let several people answer calls

When a call comes in to the support desk, any one person on duty can answer it. Should every phone ring, or should they ring one after another? What happens if nobody answers? A call queue gathers these rules under a single number.

A call that arrives at a queue is not dropped; it waits. Meanwhile, the caller hears music on hold, and MikoPBX rings the phones of the employees registered as "agents" according to the strategy you chose.

## Create a queue

Open "Call queues" in the menu, press "Create new queue", set a name and a number, and add employees to "Queue agents".

![The call queue form. Bob and Alice are added as agents of the queue with number 2010](../images/screen-queue-form.jpg)

You can reorder the agents with the handle at the left edge. With a strategy that rings agents in turn, this order is the order in which they are called.

## Choose a ringing strategy

Use "Agent dialing strategy" to choose whose phone rings, and in what order.

| On the screen | Value | Behavior |
|---|---|---|
| All simultaneously | `ringall` | Rings all phones at once |
| Linear | `linear` | Rings in order from the top of the list. Always starts from the top |
| Sequentially round-robin | `rrmemory` | Rings in order. Starts after the agent who answered last time |
| Least busy (by time) | `leastrecent` | Rings the agent whose last call ended longest ago |
| Least busy (by load) | `fewestcalls` | Rings the agent who has answered the fewest calls |
| Random | `random` | Picks at random from the agents who are free |

With a strategy that rings in turn, "Agent dialing attempt time" under "Advanced settings" sets how many seconds each agent's phone rings.

As an example, set queue 2010 to the "Linear" strategy with an attempt time of 8 seconds, and call it from Carol (206). If you leave Bob, who is first, unanswered, the call moves to Alice after 8 seconds. After Alice answers, the state of the queue looks like this.

```console
$ docker exec mikopbx asterisk -rx 'queue show QUEUE-E3BF05D5'
QUEUE-E3BF05D5 has 0 calls (max unlimited) in 'linear' strategy (7s holdtime, 11s talktime), W:0, C:2, A:0, SL:0.0%, SL2:0.0% within 0s
   Members: 
      205 (Local/205@internal/n from hint:205@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 23 secs ago) (login was 92 secs ago)
      204 (Local/204@internal/n from hint:204@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 68 secs ago) (login was 92 secs ago)
   No Callers
```

Inside Asterisk, a queue is called not by its number but by an ID such as `QUEUE-E3BF05D5`. You can find the ID at the end of the URL when you open the queue's form. Each line under `Members` is an agent, and shows how many calls the agent has taken and how long ago the last one was. Run `queue show` without an argument to display all queues.

## Decide how agents and callers are treated

"Advanced settings" has separate groups of settings for the agent side and for the caller side.

| Item | Contents |
|---|---|
| Agent rest time after call processing, before starting to accept new calls | The number of seconds an agent who has finished a call is left alone before being rung again |
| Receive new calls during conversation | Whether to ring agents who are already on a call |
| What the caller hears while waiting | Music on hold, or ring signals |
| Announce current position in queue | Reads out the caller's place in line to the caller |
| Announce estimated waiting time | Reads out the expected wait to the caller |
| Advertisement phrase or additional announcement | A sound file that is played repeatedly while the caller waits |
| Short queue name to display before caller's CallerID, e.g. "Sales" | Shows on the agent's phone which queue a call came through |

## Decide where unanswered calls go

"Call routing on failures" lets you set two destinations for calls that the queue could not answer. "Scenario #1" is the destination when a caller has waited longer than the number of seconds you set. "Scenario #2" is the destination when the queue has no agents at all.

**If both are left empty, callers keep waiting until someone answers.** For a queue where everyone may be away from their desks during business hours, set Scenario #1 to a main employee or to another queue.
