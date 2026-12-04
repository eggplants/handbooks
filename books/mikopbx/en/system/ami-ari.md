# AMI and ARI: control Asterisk from external programs

You may want to show customer information on a screen when a call arrives, or feed call states into a monitoring system. Two interfaces of the Asterisk inside MikoPBX have been used for such integrations: AMI and ARI.

| | AMI (Asterisk Manager Interface) | ARI (Asterisk REST Interface) |
|---|---|---|
| How to connect | Connect to TCP port 5038 and exchange text | Connect with HTTP and WebSocket to port 8088 (port 8089 for HTTPS) |
| Good at | Receiving call events. Originating calls | Controlling each call individually from your own program |
| Initial state | Enabled | Disabled |

Both are connection points that operate Asterisk directly, and are not meant for changing MikoPBX's settings. For settings operations such as adding an employee or changing a route, use the REST API ([API keys: call the REST API](api-keys.md)).

## Create an AMI user

Open "AMI access" in the menu and the list of AMI users appears. A user named `1cami` is included as a sample.

![The list of AMI users. For each type of permission, read (R) and write (W) are shown](../images/screen-ami-list.png)

Press "Add AMI user" and decide the username, password, and permissions. Permissions are granted per type, with read and write given separately. Read is the permission to receive events of that type. Write is the permission to execute operations of that type.

| Permission type | What it concerns |
|---|---|
| call | The start, end, and state changes of calls |
| cdr | Call records |
| originate | Operations that place calls |
| reporting | Queries about the system state |
| command | Running Asterisk commands |
| system | Operating Asterisk itself |

**The write permissions `command` and `originate` are powerful.** With `command`, anyone can run any Asterisk command, and with `originate`, anyone can make calls to any number. Grant only what the integrating system needs, and also limit the sources with "Network filter".

## Try connecting to AMI

A user named `monitor` was created, with `call`, `reporting`, `system`, and `command` for read and `command` for write. AMI is a text protocol, so you can check it with `nc`. Log in, run one command, and log off.

```console
$ printf 'Action: Login\r\nUsername: monitor\r\nSecret: %s\r\n\r\nAction: Command\r\nCommand: core show channels count\r\n\r\nAction: Logoff\r\n\r\n' "$AMI_SECRET" \
    | nc -w 3 172.17.0.2 5038
Asterisk Call Manager/11.0.0
Response: Success
Message: Authentication accepted

Event: FullyBooted
Privilege: system,all
Uptime: 333
LastReload: 14
Status: Fully Booted

Response: Success
Message: Command output follows
Output: 0 active channels
Output: 0 active calls
Output: 0 calls processed

Response: Goodbye
Message: Thanks for all the fish.
```

`172.17.0.2` is the address of MikoPBX. If you send an operation for a permission you did not grant, `Response: Error` and `Message: Permission denied` come back.

## Enable ARI

ARI is disabled at first. When you turn on ARI on the "AMI&ARI" tab of "General settings", a screen for ARI users appears in the menu, under the name "ARI Access".

Once you create a user, you can call ARI with the username and password. The URL has the prefix `/asterisk`.

```console
$ curl -s -u "acme-app:$ARI_PASSWORD" http://127.0.0.1:8088/asterisk/ari/endpoints/PJSIP/204
{
  "technology": "PJSIP",
  "resource": "204",
  "state": "online",
  "channel_ids": []
}
```

This example is called from inside the container. To use it from outside, make port 8088 or 8089 reachable, and limit the sources in the "AJAM,WebRTC,ARI" column of the firewall.

In the user form, "Applications" is the field that limits the names of the Stasis applications that user can use. If it is empty, there is no restriction.

## AJAM

AJAM, on the "AMI&ARI" tab, is an interface for performing the same operations as AMI over HTTP, and it uses the same ports as ARI. Older integration software sometimes uses it. If you do not use it, you can turn it off.
