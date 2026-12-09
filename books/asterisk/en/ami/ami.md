# AMI: control the PBX over TCP

You want to pass the state of the calls on the PBX to other systems in real time. You want the receptionist's screen to show "alice is on a call". You want an outside program to have a call placed. AMI exchanges commands (Actions) and events (Events) over a single TCP connection.

## Enabling it

AMI is disabled by default. In `manager.conf`, write the setting that enables it, and a user.

```ini
; /etc/asterisk/manager.conf
[general]
enabled = yes
port = 5038
bindaddr = 127.0.0.1

[admin]
secret = ami-secret-1
deny = 0.0.0.0/0.0.0.0
permit = 127.0.0.1/255.255.255.255
read = system,call,log,verbose,command,agent,user,config,reporting
write = system,call,command,originate,reporting
```

| Option | Meaning |
|---|---|
| `enabled` | Enable AMI. It is `no` in the sample |
| `bindaddr` | The address to listen on. **The default in the sample is `0.0.0.0` (all addresses), and left that way, connections are possible from anywhere on the network.** If you use AMI from the same machine, set it to `127.0.0.1` |
| `[admin]` | The name of the user |
| `secret` | The password |
| `deny`, `permit` | The sources to refuse and to allow. Refuse everything first, then allow only the addresses that are needed |
| `read` | The classes of Events that this user can receive |
| `write` | The classes of Actions that this user can execute |

Grant only the `read` and `write` classes that are needed. For example, a program that only watches the state of calls gets just `read = call` and no `write`.

```console
$ asterisk -rx 'manager show settings' | head -n 6

Global Settings:
----------------
  Manager (AMI):             Yes
  Web Manager (AMI/HTTP):    No
  TCP Bindaddress:           127.0.0.1:5038
$ asterisk -rx 'manager show users'

username
--------
admin
-------------------
1 manager users configured.
```

## Connecting and sending commands

An AMI message is text: lines of `field: value`, ended by an empty line. With `nc`, connect, log in, get the status, run a CLI command, and disconnect.

```console
$ bash -c "printf 'Action: Login\r\nUsername: admin\r\nSecret: ami-secret-1\r\n\r\nAction: CoreStatus\r\n\r\nAction: Command\r\nCommand: core show uptime\r\n\r\nAction: Logoff\r\n\r\n' | nc -q 2 127.0.0.1 5038"
Asterisk Call Manager/13.0.0
Response: Success
Message: Authentication accepted

Event: FullyBooted
Privilege: system,all
Uptime: 22
LastReload: 0
Status: Fully Booted

Response: Success
CoreStartupDate: 2026-12-07
CoreStartupTime: 13:40:16
CoreReloadDate: 2026-12-07
CoreReloadTime: 13:40:38
CoreCurrentCalls: 0
CoreProcessedCalls: 0

Response: Success
Message: Command output follows
Output: System uptime: 22 seconds
Output: Last reload: 0 seconds

Response: Goodbye
Message: Thanks for all the fish.
```

The first line, `Asterisk Call Manager/13.0.0`, is the version of the AMI protocol. `Action: Login` authenticates, and `Response: Success` comes back. `CoreStatus` returns the startup time and the number of calls. `Command` runs a CLI command and returns the result in `Output:` lines.

## Having a call placed: `Originate`

`Originate` is the Action that has a call placed. Specify the destination in `Channel` and, in `Application`, the application to run once the call is answered. Here the Events received are narrowed to `call`.

```console
$ bash -c "(printf 'Action: Login\r\nUsername: admin\r\nSecret: ami-secret-1\r\nEvents: call\r\n\r\n'; sleep 0.5; printf 'Action: Originate\r\nChannel: PJSIP/alice\r\nApplication: Playback\r\nData: hello-world\r\nCallerID: Reminder <5550100>\r\nTimeout: 15000\r\nAsync: true\r\nActionID: orig-1\r\n\r\n'; sleep 6; printf 'Action: Logoff\r\n\r\n') | nc -q 8 127.0.0.1 5038 | grep -E '^(Response|Event|Message|ActionID|ChannelStateDesc|Application)' | cut -c1-80"
Response: Success
Message: Authentication accepted
Response: Success
ActionID: orig-1
Message: Originate successfully queued
Event: Newchannel
ChannelStateDesc: Down
Event: NewCallerid
ChannelStateDesc: Down
Event: NewConnectedLine
ChannelStateDesc: Down
Event: DialBegin
Event: Newstate
ChannelStateDesc: Ringing
Event: DeviceStateChange
Event: DialState
Event: OriginateResponse
ActionID: orig-1
Response: Success
Application: Playback
Event: Newstate
ChannelStateDesc: Up
Event: DialEnd
Event: DeviceStateChange
Event: Hangup
ChannelStateDesc: Up
Event: DeviceStateChange
Response: Goodbye
Message: Thanks for all the fish.
```

After `Originate successfully queued` (the command was accepted), Events flowed in this order: `Newchannel` (a channel was created), `Newstate` (`Ringing`, `Up`), `OriginateResponse` (the result of the call), and `Hangup` (the call ended). `ActionID` is a tag that the program attaches to a command. The same value is attached to the `Response`, so you can tell which command a reply belongs to.

## Uses and cautions

AMI is used for reception screens (showing the state of calls), click-to-call features, and the integration of call records. Many languages have AMI libraries.

**AMI authentication is only a password and the source address of the connection.** It is not encrypted, so when it crosses a network, use TLS (`tlsenable` in `manager.conf`) or a VPN. Granting `system` or `command` in `write` allows operations such as stopping the PBX or rereading the configuration. Granting `originate` allows calls to outside lines, which makes it a way in for fraudulent use that incurs charges.

AMI can also be used over HTTP (`http.conf` and `webenabled` in `manager.conf`). For external applications written from now on, however, ARI is recommended ([ARI](../ari/README.md)).
