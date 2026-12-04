# IVR menu: route calls with voice prompts

"Press 1 for support, 2 for sales." This announcement, which you often hear when you call a main number, is an IVR (interactive voice response). The digit the caller presses decides where the call goes, so nobody is needed to answer first and transfer the call.

![When a caller reaches an IVR menu, a voice prompt plays, and the digit the caller presses decides the destination](../images/ivr-flow.svg)

To create an IVR menu, you decide which audio to play and the destination for each digit. Register the audio first ([Sound files: register audio and music on hold](sound-files.md)).

## Create the menu

Open "IVR menu" in the menu and press "Create new IVR menu".

![The lower half of the IVR menu form. Digit 1 is assigned to a queue and digit 2 to an employee](../images/screen-ivr-form.jpg)

| Item | Contents |
|---|---|
| Menu name | The name that appears in lists and in the choice of destinations |
| Voice greeting | The sound file played to a caller who enters the menu |
| Actions on extension dialing | Pairs of a digit and the destination for when that digit is pressed. Press "Add" to add more |
| Number of repeats before transferring to default number | How many times to replay the audio when nothing is pressed |
| Input timeout for extension after which voice greeting repeats | The number of seconds to wait for a digit after the audio finishes |
| Default number | Where to go when nothing is pressed even after the repeats are used up |
| Allow dialing any internal extension | Lets callers press an extension number that is not in the menu and connect directly |
| IVR menu number | The number of this menu |

## Check how it works

Set up the menu with number 2020 so that 1 goes to queue 2010 and 2 goes to Carol (206), and call it from Alice (204). While the audio is playing, the channel is inside the IVR menu.

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000011                                               s@ivr-2020:11                    Up      BackGround(/offload/asterisk/s
1 active channel
1 active call
13 calls processed
```

`ivr-2020` in `Location` represents this menu. If you press 1 here, the call moves to queue 2010 and the agents' phones ring.

## Direct entry of an extension number

With "Allow dialing any internal extension" turned on, a caller can press an extension number such as `204` during the announcement and connect directly to the person they want. This is convenient for business contacts who know the extension of the person in charge.

When you turn it on, make sure the digits assigned in the menu do not overlap with the first digit of the extension numbers. If a menu assigns a destination to 1 and you also use extensions that begin with `1`, it is ambiguous whether pressing 1 takes the destination immediately or waits for more digits. If you keep extensions in the 200s and the menu digits at 1 and 2, as in this book's examples, they do not overlap.

## Chain menus

The destination can also be another IVR menu. For a hierarchy in which the first level asks for the department and the second asks for the purpose, create two menus and link them. Each added level lengthens the time before the caller reaches the person they want, so it is safer to stop at two levels.
