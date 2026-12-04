# Conferences: create a conference room

When three or more people want to talk, connecting them one at a time by transferring calls is a hassle. A conference is a room that connects everyone who dials the same number. No reservation is needed: anyone who knows the number can dial it and enters the room at that moment.

## Create a conference room

Open "Conferences" in the menu and press "Add conference". There are only three fields.

| Field | Contents |
|---|---|
| Conference room name | The name shown in the list |
| Number | The number of the conference room |
| Conference PIN code | A PIN that callers must enter to join. If it is empty, anyone can join |

The sample data includes "Main conference room" with number 1111.

## See who is in the room

With Alice (204) and Carol (206) both having dialed 1111, list the conference rooms.

```console
$ docker exec mikopbx asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1111                                  2      0 No     No
```

If you add the number of the conference room, the channels of the people in it are listed.

```console
$ docker exec mikopbx asterisk -rx 'confbridge list 1111'
Channel                        Flags  User Profile     Bridge Profile   Menu             CallerID
============================== ====== ================ ================ ================ ================
PJSIP/204-0000000f                    default_user     default_bridge   default_menu     Conference_Room
PJSIP/206-00000010                    default_user     default_bridge   default_menu     Conference_Room
```

## Let outside callers join

A conference room is also one of the numbers, so you can choose it as the destination of an incoming route or an IVR menu. Set a PIN code on any conference room that outside callers can enter. **If you make a conference room without a PIN code the destination of an outside line, anyone who dials that number can join the conference.**
