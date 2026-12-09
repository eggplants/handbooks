# Call parking

The person who answers says "I'll get the person in charge", makes the caller wait, and wants to take the call again on a phone at another desk. Call parking sets a call aside for a while so that another phone can retrieve it.

## Parking spaces (the parking lot)

A parked call is kept in a numbered place (a space). A set of spaces is called a parking lot. The default lot is as follows.

```console
$ asterisk -rx 'parking show'

Parking General Options
-----------------------
Dynamic Parking     :  no

Parking Lot: default
--------------------------------------------------------------------------
Parking Extension   :  700
Parking Context     :  parkedcalls
Parking Spaces      :  701-720
Parking Time        :  45 sec
Comeback to Origin  :  yes
Comeback Context    :  parkedcallstimeout (comebacktoorigin=yes, not used)
Comeback Dial Time  :  30 sec
MusicOnHold Class   :
Enabled             :  yes
Dynamic             :  no
```

| Field | Meaning |
|---|---|
| `Parking Extension` | The number to dial to park a call (700) |
| `Parking Spaces` | The range of numbers for parked calls (701 to 720) |
| `Parking Time` | How long a call can stay parked (45 seconds). After that, the call is returned to the person who parked it |
| `Comeback to Origin` | `yes` means that when the time is up, the call is returned to the phone of the person who parked it |

Change the lot in `res_parking.conf` (`res_parking.conf.sample` among the samples). Write `parkingtime`, `parkpos` (the range of spaces), and `parkext` (the parking number).

## Parking in one step

Here alice calls bob, and bob answers. To park alice, bob presses `#72` (`parkcall`) during the call. `Dial()` has `k`, which allows the called party to park.

```console
$ sed -i 's/^\[featuremap\]$/[featuremap]\nparkcall => #72/' /etc/asterisk/features.conf
```

```ini
; /etc/asterisk/extensions.conf
[internal]
include => parkedcalls
exten => 200,1,Dial(PJSIP/bob,20,kK)
 same => n,Hangup()
exten => 700,1,Park()
```

`include => parkedcalls` makes the numbers of the `parkedcalls` context (701 to 720), which retrieve parked calls, callable from `[internal]`. The `Park()` at `700` is an extension for parking a call directly by dialing.

```console
$ bash -c "grep -E 'Parking' /var/log/asterisk/full | sed 's/.*parking_bridge.c: //'"
Parking 'PJSIP/alice-00000000' in 'default' at space 701
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,20,kK)
1 active channel
1 active call
1 call processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
57f48102-2302-4b38-918c-9ce540a85cb9 default                                  1 parking         holding_bridge  00:00:04
```

`Parking 'PJSIP/alice-…' in 'default' at space 701` appears: alice was parked in space 701. The call of alice is in a bridge whose `Type` is `parking` (`holding_bridge`), listening to music on hold. The moment bob parked the call, bob left it.

## Retrieving a call

When carol calls `701`, carol takes over the parked call.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,20,kK)
PJSIP/carol-00000002                                             701@internal:1                   Up      ParkedCall(default,701)
2 active channels
2 active calls
2 calls processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
2ab5656a-4c1c-405b-95ab-cffef230d203 <unknown>                                2 basic           simple_bridge   00:00:03
57f48102-2302-4b38-918c-9ce540a85cb9 default                                  0 parking         holding_bridge  00:00:07
```

The channel of carol executed `ParkedCall(default,701)` and was connected to alice. The `parking` bridge is empty, and alice and carol are in an ordinary bridge.

**Once `Parking Time` has passed, a parked call is returned to the person who parked it.** If the time passes before anyone is settled on to retrieve it, the call returns to the phone that parked it and rings there. If the person who parked it is gone (has hung up), the call is disconnected. The usual practice after parking is to tell the person who will retrieve the call the number of the space (701) by word of mouth.

## Showing the parking state

To show the parking state (free spaces and spaces in use) with lamps on the phones, use `parkinghints = yes` in `res_parking.conf`. It creates a state hint for each space ([Hints and extension states](../device-states/hints.md)). This setting was not verified by running it.
