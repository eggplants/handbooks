# In-call feature codes

In the middle of a call, you want to transfer or park the call with the dial keys, even on a phone with no "transfer" button. In `features.conf`, you write the key sequences to press during a call and the features they invoke.

## Checking the built-in features

```console
$ asterisk -rx 'features show'
Builtin Feature           Default Current
---------------           ------- -------
Pickup                    *8      *8
Blind Transfer            #       #
Attended Transfer
Disconnect Call           *       *
Park Call
One Touch MixMonitor

Dynamic Feature           Default Current
---------------           ------- -------
(none)

Feature Groups:
---------------
(none)
```

The built-in features are pickup (`*8`), blind transfer (`#`), disconnect (`*`), attended transfer, call parking, and one-touch recording. Of these, only three have a key sequence set: pickup, blind transfer, and disconnect. For the rest, assign a sequence by writing it in `[featuremap]` of `features.conf`.

In `[featuremap]` of `features.conf`, write pairs of a feature and a key sequence.

```ini
; /etc/asterisk/features.conf
[featuremap]
parkcall => #72
blindxfer => #1
```

| Option | Default | Meaning |
|---|---|---|
| `blindxfer` | `#` | Blind transfer (hand the call over without waiting for the other party to answer) |
| `atxfer` | None | Attended transfer (hand the call over after confirming that the other party answers) |
| `disconnect` | `*` | Hang up the call |
| `parkcall` | None | Park the call ([Call parking](parking.md)) |
| `automixmon` | None | Record the call (one-touch recording) |

The default `#` of `blindxfer` starts with the same `#` as other key sequences (such as `#72`), which is confusing. Here it is changed to `#1`.

```console
$ sed -i 's/^\[featuremap\]$/[featuremap]\nparkcall => #72\nblindxfer => #1/' /etc/asterisk/features.conf
$ asterisk -rx 'core reload'
```

```console
$ asterisk -rx 'features show' | head -n 8
Builtin Feature           Default Current
---------------           ------- -------
Pickup                    *8      *8
Blind Transfer            #       #1
Attended Transfer
Disconnect Call           *       *
Park Call                         #72
One Touch MixMonitor
```

`Blind Transfer` is now `#1`, and `Park Call` is `#72`.

## Allowing features with `Dial()` options

Writing feature codes in `features.conf` is not enough to use them. **Specify the features that may be used as options of the `Dial()` that connects the call.** The options distinguish the feature and the side that may use it (the caller or the called party) by uppercase and lowercase.

| Feature | Called party | Caller |
|---|---|---|
| Transfer (`blindxfer`, `atxfer`) | `t` | `T` |
| Parking (`parkcall`) | `k` | `K` |
| Disconnect (`disconnect`) | `h` | `H` |
| Recording (`automixmon`) | `x` | `X` |

With `Dial(PJSIP/bob,20,kKtT)`, both bob and the caller can park and transfer.

## How this differs from the transfer button of a phone

IP phones have their own feature for transferring a call (they ask the PBX for the transfer with a message called `REFER`). The transfer button of a phone is a separate mechanism from feature codes and works regardless of the `Dial()` options. Feature codes are useful with phones that have no transfer button and with analog phones.

The next section, [Call parking](parking.md), runs an example of a call that uses a feature code.
