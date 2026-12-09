# `ConfBridge()`: create a conference room

Three or more people want to talk. You create a conference room under a number, and everyone joins by calling the same number.

## Entering a conference room

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 900,1,ConfBridge(1234)
 same => n,Hangup()
```

`ConfBridge(1234)` puts the caller into the conference room named `1234`. A conference room is created when the first participant enters and disappears when the last one leaves.

The three users alice, bob, and carol call `900`.

```console
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1234                                  3      0 No     No
$ asterisk -rx 'confbridge list 1234'
Channel                        Flags  User Profile     Bridge Profile   Menu             CallerID
============================== ====== ================ ================ ================ ================
PJSIP/alice-00000000                  default_user     default_bridge   default_menu     alice
PJSIP/bob-00000001                    default_user     default_bridge   default_menu     bob
PJSIP/carol-00000002                  default_user     default_bridge   default_menu     carol
```

Three people are in conference room `1234`. `User Profile`, `Bridge Profile`, and `Menu` are the profiles from `confbridge.conf` that apply to each participant.

## Profiles

`confbridge.conf` holds three kinds of sets of settings (profiles).

| Kind | Default name | Contents |
|---|---|---|
| Conference room (`bridge`) | `default_bridge` | Settings of the conference room: recording, the maximum number of participants, the mixing method, and so on |
| Participant (`user`) | `default_user` | Settings of a participant: whether they are an administrator, whether they enter muted, whether they hear music on hold |
| Menu (`menu`) | `default_menu` | The menu that participants use with keys during the conference (mute, checking the number of participants, and so on) |

Specify profiles as in `ConfBridge(conference,bridge-profile,user-profile,menu)`. When they are omitted, the `default_*` profiles are used.

## Turning off conference announcements (new in 24.0.0)

A conference room has an announcer channel (`CBAnn`) for telling everyone by sound when someone joins or leaves. In 24.0.0, `announcements` was added to the bridge profile. Set to `no`, it stops announcements to the whole conference, and each conference room has one announcer channel and one thread fewer. The default, `yes`, is the behavior up to now.

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
CBAnn/1234-00000000;1                                            s@default:1                      Up      (None)
CBAnn/1234-00000000;2                                            s@default:1                      Up      (None)
PJSIP/alice-00000000                                             900@internal:1                   Up      ConfBridge(1234)
PJSIP/bob-00000001                                               900@internal:1                   Up      ConfBridge(1234)
PJSIP/carol-00000002                                             900@internal:1                   Up      ConfBridge(1234)
5 active channels
3 active calls
3 calls processed
```

Besides the channels of the three participants, the default conference room `1234` has the announcer channels `CBAnn/1234-…;1` and `;2` (`5 active channels`).

```ini

[quiet_bridge](default_bridge)
type=bridge
announcements=no
```

```ini

exten => 901,1,ConfBridge(1235,quiet_bridge)
 same => n,Hangup()
```

```console
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1235                                  2      0 No     No
$ asterisk -rx 'core show channels' | tail -n 4
PJSIP/bob-00000004                                               901@internal:1                   Up      ConfBridge(1235,quiet_bridge)
2 active channels
2 active calls
5 calls processed
```

In conference room `1235`, which uses `quiet_bridge`, only the channels of the participants remain, and there is no `CBAnn` (`2 active channels`). On a PBX that runs many conference rooms, this reduces the number of channels and threads.

## Administrators and the commands that control a conference room

Participants can be controlled from the CLI with the `confbridge` commands (mute them, make them leave, lock the conference room). To manage participants, use `admin=yes` and `marked=yes` in the user profile. Another setting keeps the conference from starting until an administrator arrives (`wait_marked`). These were not verified by running them.
