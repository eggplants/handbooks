# Building an auto attendant

Build an auto attendant that sorts calls to the main number by key press: sales to bob, support to carol, and everything else to reception (alice).

## Recording the prompt

Record the prompt of the auto attendant in your own words. You can record from a phone with `Record()`. The recording goes in `/var/lib/asterisk/sounds/custom`, the place for your own sounds.

```console
$ bash -c "mkdir -p /var/lib/asterisk/sounds/custom && chown asterisk:asterisk /var/lib/asterisk/sounds/custom && ls -ld /var/lib/asterisk/sounds/custom"
drwxr-xr-x 2 asterisk asterisk 4096 Dec  7 13:53 /var/lib/asterisk/sounds/custom
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 510,1,Answer()
 same => n,Record(/var/lib/asterisk/sounds/custom/greeting.ulaw,2,4,k)
 same => n,Playback(custom/greeting)
 same => n,Hangup()
```

`Record(filename.format,silence,maxduration,options)` records the audio that comes from the phone after a beep. The option `k` keeps the recording even if the caller hangs up. The phone in this environment sends a test tone (a tone of constant pitch) instead of a real voice, so the recording contains a tone, not speech. In a real auto attendant, a member of staff reads the prompt in their own voice.

```console
$ ls -l /var/lib/asterisk/sounds/custom
total 32
-rw-r--r-- 1 asterisk asterisk 32000 Dec  7 13:53 greeting.ulaw
```

The 4-second recording became a `greeting.ulaw` of 32000 bytes (`ulaw` is 8000 bytes per second).

## Writing the menu

```ini
; /etc/asterisk/extensions.conf
[aa]
exten => s,1,Answer()
 same => n,Set(TRIES=0)
 same => n(menu),Set(TRIES=$[${TRIES}+1])
 same => n,GotoIf($[${TRIES}>3]?bye)
 same => n,Background(custom/greeting)
 same => n,WaitExten(2)
 same => n,Goto(menu)
 same => n(bye),Playback(vm-goodbye)
 same => n,Hangup()

exten => 1,1,NoOp(to sales)
 same => n,Dial(PJSIP/bob,20)
 same => n,Hangup()
exten => 2,1,NoOp(to support)
 same => n,Dial(PJSIP/carol,20)
 same => n,Hangup()
exten => 0,1,NoOp(to reception)
 same => n,Dial(PJSIP/alice,20)
 same => n,Hangup()

exten => i,1,Playback(pbx-invalid)
 same => n,Goto(s,menu)

[internal]
exten => 520,1,Goto(aa,s,1)
```

- `s`: the first destination on entering the auto attendant. `s` is the name used for an extension without a number (no number was dialed).
- `TRIES`: the number of times the menu has been heard. After more than 3 times, play a prompt and hang up. If the prompt were repeated every time the caller pressed nothing or made a mistake, it would go on forever.
- `Background(custom/greeting)` followed by `WaitExten(2)` waits 2 seconds for a key after the prompt. If nothing is pressed, the `Goto(menu)` that follows returns to the start of the menu. **If a line follows `WaitExten()`, then after the timeout the dialplan goes on to that next line, not to `t`.** `t` is used when `WaitExten()` is the last line of its extension ([`Background()` and `WaitExten()`: branch on a key press](../dialplan/interactive.md)).
- `1`, `2`, `0`: the choices of the menu. They ring bob, carol, and alice respectively.
- `i`: for an invalid key. It plays a prompt and returns to the menu.

## Trying it

`520` enters the auto attendant (in practice you point incoming outside calls here). Press `1` at the menu.

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/(\"PJSIP[^\"]*\", /(/; s/ in new stack//'"
[520@internal:1] Goto("aa,s,1")
[s@aa:1] Answer("")
[s@aa:2] Set("TRIES=0")
[s@aa:3] Set("TRIES=1")
[s@aa:4] GotoIf("0?bye")
[s@aa:5] BackGround("custom/greeting")
[1@aa:1] NoOp("to sales")
[1@aa:2] Dial("PJSIP/bob,20")
$ asterisk -rx 'core show channels' | grep -E 'PJSIP'
PJSIP/alice-00000001                                             1@aa:2                           Up      Dial(PJSIP/bob,20)
PJSIP/bob-00000002                                               1@internal:1                     Ringing AppDial((Outgoing Line))
```

Pressing `1` partway through `Background()` ran `1@aa`, and bob's phone rang.

If you wait without pressing anything, the prompt repeats, and the call is cut off after 3 times.

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/(\"PJSIP[^\"]*\", /(/; s/ in new stack//' | grep -E 'Set|Playback|WaitExten|Hangup|Goto'"
[520@internal:1] Goto("aa,s,1")
[s@aa:2] Set("TRIES=0")
[s@aa:3] Set("TRIES=1")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=2")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=3")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=4")
[s@aa:4] GotoIf("1?bye")
[s@aa:8] Playback("vm-goodbye")
[s@aa:9] Hangup("")
```

Each time `WaitExten()` times out, `Goto(menu)` returns to the menu and `TRIES` increases. When `TRIES` reached 4, `GotoIf()` moved to `bye`, and the dialplan played `vm-goodbye` and hung up.

## Switching by time of day

Change the prompt outside business hours. At the top of `s`, `GotoIfTime()` branches to the out-of-hours path.

```ini
; An example layout (not run)
exten => s,1,Answer()
 same => n,GotoIfTime(09:00-18:00,mon-fri,*,*?open:closed)
 same => n(closed),Playback(custom/closed)
 same => n,VoiceMail(100@default,u)
 same => n,Hangup()
 same => n(open),Set(TRIES=0)
 same => n(menu),...
```

Record an out-of-hours prompt (`custom/closed`) and send the call to voicemail after it ([`VoiceMail()` and `VoiceMailMain()`: use voicemail](../voicemail/dialplan.md)). The time of day is judged by the clock of the computer that runs Asterisk ([`GotoIf()` and `GotoIfTime()`: branch on a condition](../dialplan-advanced/branching.md)).

## Pointing outside calls at it

To connect incoming calls from the outside line provider to the auto attendant, have the extension of the main number in the outside line context go to `Goto(aa,s,1)` ([Outbound and inbound calls](../trunks/routing.md)).

```ini
; An example layout (not run)
[from-itsp]
exten => 5550100,1,Goto(aa,s,1)
```

## Things to watch out for in the design

- Keep the menu shallow and short. Limit it to three or four choices, and announce the most common choice first.
- Leave a way out of the menu. Make a path that puts people whose business is not on the menu through to a person, such as `0` for reception.
- Do not keep playing the prompt while waiting for a key. Wait a short time after the prompt (2 seconds in the example above) so that the caller can press an answer easily.
- If you allow callers to dial extension numbers, make sure the menu keys do not overlap with the leading digits of the extension numbers. If `1` is sales and you also allow extension `100`, then after `1` is pressed `WaitExten()` waits for the following digits and does not go to `1` at once.
