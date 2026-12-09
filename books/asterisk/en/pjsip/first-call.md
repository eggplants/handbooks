# The first call

The phones of alice and bob have registered. Next, alice rings bob. For that, Asterisk needs a procedure (a dialplan) that receives the number alice dialed and handles it. This section writes only the minimum needed to make the call work. The chapter [Dialplan basics](../dialplan/README.md) explains how to write a dialplan.

## Assigning extension numbers

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

`[internal]` is the same name as in `context=internal`, written in the `endpoint` in `pjsip.conf`. Calls arriving from alice's phone are handled from here. `exten => 200,1,Dial(PJSIP/bob,30)` means "when 200 is dialed, ring `PJSIP/bob` (bob's extension) for up to 30 seconds". `600` answers, plays an English sound (`hello-world`), and hangs up.

To reread only the dialplan, use `dialplan reload`.

```console
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '100' =>          1. Dial(PJSIP/alice,30)                       [extensions.conf:3]
  '200' =>          1. Dial(PJSIP/bob,30)                         [extensions.conf:4]
  '600' =>          1. Answer()                                   [extensions.conf:5]
                    2. Playback(hello-world)                      [extensions.conf:6]
                    3. Hangup()                                   [extensions.conf:7]

-= 3 extensions (5 priorities) in 1 context. =-
```

## A call from alice to bob

Call `200` from alice's phone. Look at Asterisk once bob's phone has started ringing.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Ring    Dial(PJSIP/bob,30)
PJSIP/bob-00000001                                               200@internal:1                   Ringing AppDial((Outgoing Line))
2 active channels
1 active call
1 call processed
```

There are two channels. One is the channel connected to alice's phone (`PJSIP/alice-00000000`), which is executing `200@internal:1` in the dialplan (priority 1 of `200` in the context `internal`). The other is the channel that Asterisk created to call bob (`PJSIP/bob-00000001`), and it is `Ringing`. The digits at the end of a channel name are a serial number over the channels created since Asterisk started.

When bob picks up (answers), the two channels enter a bridge.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,30)
PJSIP/bob-00000001                                               (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
1 call processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
432e874b-5c22-43df-8870-1dff3b76582d <unknown>                                2 basic           native_rtp      00:00:02
$ asterisk -rx 'pjsip show channelstats'

                                             ...........Receive......... .........Transmit..........
 BridgeId ChannelId ........ UpTime.. Codec.   Count    Lost Pct  Jitter   Count    Lost Pct  Jitter RTT....
 ===========================================================================================================

 432e874b alice-00000000     00:00:04 ulaw        0       0    0   0.000      0       0    0   0.000   0.000
 432e874b bob-00000001       00:00:04 ulaw        0       0    0   0.000      0       0    0   0.000   0.000

Objects found: 2
```

Both channels are now `Up` (in a call). `bridge show all` has one bridge that holds the two channels. `native_rtp` under `Technology` is the kind of bridge that passes RTP straight through, without extracting the audio. The same `native_rtp` is displayed when the phones exchange audio directly and when Asterisk forwards the RTP, so this display alone cannot tell the two apart.

The clue for telling them apart is `pjsip show channelstats`. This table shows, for each channel, the number of packets that Asterisk received (`Receive`) and sent (`Transmit`). Here, several seconds into the call, `Count` is 0 in both directions. **No audio packets pass through Asterisk, so the phones are exchanging audio directly.** `direct_media` in `pjsip.conf` is enabled by default. When the conditions are met, Asterisk sends a re-INVITE to both phones after the answer, telling each the audio destination of the other, and reconnects the audio directly. If you log at `verbose(4)`, the line `Remotely bridged 'PJSIP/alice-…' and 'PJSIP/bob-…' - media will flow directly between them` appears.

Hang up the call.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
0 active channels
0 active calls
1 call processed
$ grep -E 'Executing|Called|is ringing|answered|hungup' /var/log/asterisk/full
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,30") in new stack
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] app_dial.c: Called PJSIP/bob
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
[Dec  7 12:43:26] VERBOSE[47128][C-00000001] app_dial.c: PJSIP/bob-00000001 answered PJSIP/alice-00000000
```

The `full` log keeps a record of how the dialplan was executed. It shows which number was dialed and which applications ran in what order. It is the first clue when you look into a problem with a call.

## Routing the audio through Asterisk

In some environments the phones cannot connect to each other directly: phones on the inside and the outside of NAT, for example, or calls that Asterisk records. In those cases, disable `direct_media` to route the audio through Asterisk.

```console
$ sed -i '/^type=endpoint/a direct_media=no' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
eeb58625-8841-434a-beea-9f7aa7c114e9 <unknown>                                2 basic           native_rtp      00:00:03
$ asterisk -rx 'pjsip show channelstats'

                                             ...........Receive......... .........Transmit..........
 BridgeId ChannelId ........ UpTime.. Codec.   Count    Lost Pct  Jitter   Count    Lost Pct  Jitter RTT....
 ===========================================================================================================

 eeb58625 alice-00000002     00:00:06 ulaw      156       0    0   0.000    158       0    0   0.001   0.000
 eeb58625 bob-00000003       00:00:06 ulaw      158       0    0   0.000    156       0    0   0.001   0.000

Objects found: 2
```

`bridge show all` still says `native_rtp`, as before. `Count`, on the other hand, has passed 150. Asterisk receives the audio packets from alice's phone and sends them on to bob unchanged. The log shows `Locally RTP bridged 'PJSIP/alice-…' and 'PJSIP/bob-…' in stack`. No codec conversion is needed, so Asterisk forwards the packets without extracting the audio.

## Playing an English prompt

Calling `600` plays `hello-world`. It is the simplest way to confirm on the phone that audio arrives.

```console
$ grep -E 'Playing|Executing' /var/log/asterisk/full | tail -n 4
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000004", "") in new stack
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000004", "hello-world") in new stack
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] file.c: <PJSIP/alice-00000004> Playing 'hello-world.ulaw' (language 'en')
[Dec  7 12:43:38] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000004", "") in new stack
```
