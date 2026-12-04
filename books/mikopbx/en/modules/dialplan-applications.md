# Dialplan applications: attach custom logic to a number

"When someone dials this number, read out the extension number of the caller." The forms on the screen have no field for a setting like this. In the Asterisk dialplan, though, it takes a few lines. A dialplan application is the place where you create one number and write yourself the processing that runs on it.

The echo test (`10003246`) used in [Create extensions and make a call](../basics/first-call.md) is also a dialplan application that comes as a sample.

## Create an application

Open "Dialplan applications" in the menu and press "Add new", and a form with two tabs opens.

On the "Application parameters" tab, you set the name, the number ("Number to call application"), and the "Code type". The code type is the choice between "Asterisk dialplan", in which you write the processing in the Asterisk dialplan, and "PHP-AGI script", in which you write it in PHP.

Write the processing on the "Program code" tab.

![The "Program code" tab of a dialplan application. The processing for number 2500 is written in dialplan](../images/screen-dialplan-app-code.png)

When you write in dialplan, write one step per line in the form "priority,application". Use `1` as the priority of the first line, and `n` for the lines that follow.

```text
1,Answer()
n,Gosub(dial_answer,${EXTEN},1)
n,Wait(1)
n,SayDigits(${CALLERID(num)})
n,Wait(3)
n,Hangup()
```

This example answers the call, waits 1 second, reads out the caller's number digit by digit, waits 3 seconds, and hangs up.

## The generated dialplan

When you save, the steps you wrote are written to the context named `applications` in `extensions.conf` as the definition of the number.

```console
$ docker exec mikopbx grep -A5 '_2500,1' /etc/asterisk/extensions.conf
exten => _2500,1,Answer()
	same => n,Gosub(dial_answer,${EXTEN},1)
	same => n,Wait(1)
	same => n,SayDigits(${CALLERID(num)})
	same => n,Wait(3)
	same => n,Hangup()
```

When you call `2500` from Alice's (204) phone, you can see that the channel is inside this application.

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000001                                               2500@applications:5              Up      Wait(3)                       
1 active channel
1 active call
2 calls processed
```

## Record "answered" in the call history

**If an application only answers with `Answer()`, the call is recorded in the call history as unanswered.** MikoPBX's call history does not mirror what Asterisk does as it is; it is built by MikoPBX's dialplan marking records at key points. If you put `Gosub(dial_answer,${EXTEN},1)` after `Answer()`, an "answered" record is made there.

If you call an application without the second line and one with it, the `disposition` in the call history differs as follows.

| Second line | `disposition` | `totalBillsec` |
|---|---|---|
| None | `NOANSWER` | 0 |
| `Gosub(dial_answer,${EXTEN},1)` | `ANSWERED` | 5 |

Every sample application contains this line. When you write a new one, copy a sample and rewrite it, and you will not forget to include it.

## Use it as a number

An application you create has a number, just like an employee or a queue. You can choose it as the destination of an IVR menu, as the destination of an incoming route, or as a forwarding destination for when someone is away. For processing such as "play the business hours announcement and then connect to the main queue", end the application not with `Hangup()` but with a jump to an extension, such as `Goto(internal,2010,1)`.
