# Create extensions and make a call

Put a phone on Alice's desk and another on Bob's, and let them call each other by extension. The work comes down to two things: creating two employees, and entering the connection information on each phone.

## Create the employees

Open "Extensions" in the menu and press "Add new employee". The only field you must fill in is "Username"; the form opens with values already entered in the other fields.

![The form for adding an employee. The extension number and the SIP password are filled in automatically](../images/screen-employee-form.jpg)

| Field | Contents |
|---|---|
| Username | The person's name, shown in lists, in the call history, and on the other party's phone |
| Number | A free number is entered automatically. The sample employees use 201 to 203, so the first one is 204 |
| Mobile number | A number that can serve as a forwarding destination when nobody answers at the desk |
| Email address | Where notifications such as missed calls are sent |
| Password for SIP | The password the phone uses to register. It is generated automatically |

Press "Save" to create the employee. If you create Bob the same way, his extension number is 205.

## Enter the connection information on the phones

On each phone or softphone, set the address of MikoPBX, the extension number, and the SIP password. Open "SIP client connection parameters" in the form, and the values to enter are shown for each connection method.

| Phone setting | Value to enter |
|---|---|
| Server (domain, registrar) | The IP address of the MikoPBX host |
| Username and auth username | The extension number (`204`) |
| Password | The value of "Password for SIP". Show it with the eye button, and copy it with the button at the right end |
| Transport and port | UDP or TCP, port 5060 |

The names of the settings differ from phone to phone, but these four are the values to enter. If the settings are correct, the phone registers with MikoPBX within a few seconds. In the list of employees, the circle at the left end of a registered extension turns green.

![The list of employees. For an extension whose phone is registered, the circle at the left end is green](../images/screen-employees-list.jpg)

You can also check the registration with a command. Ask Asterisk inside the container to list the registered phones.

```console
$ docker exec mikopbx asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  204/sip:204-0x55a6472678f0@172.17.0.4:33290    a4ee56be00 Avail         1.421
  Contact:  205/sip:205-0x5767103238f0@172.17.0.5:35681    8f484ee03d Avail         0.406

Objects found: 2
```

The start of each line is the extension number, and what follows `@` is the address and port of the phone. `Avail` means that the phone is answering MikoPBX's queries. The phones in this example are SIP clients running in other containers on the same host, so their addresses are `172.17.0.x`.

## Make a call

Dial `205` from the phone at 204, and Bob's phone rings. Once Bob answers, the Asterisk channels show two channels connected as one call.

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000003                                               205@internal-users:21            Up      Dial(PJSIP/205/sip:205-0x57671
PJSIP/205-00000004                                               (None)                           Up      AppDial((Outgoing Line))      
2 active channels
1 active call
2 calls processed
```

A channel represents the connection between MikoPBX and one phone. The connection to Alice's phone is `PJSIP/204-…`, the connection to Bob's is `PJSIP/205-…`, and MikoPBX bridges the two. Because the audio also passes through MikoPBX, it can record the call.

## Try it with one phone

If you have only one phone, you can check that audio works by calling the dialplan applications that come as samples.

| Number | Behavior |
|---|---|
| `10003246` | Echo test. Your voice comes back to you |
| `000064` | A 1000 Hz tone plays continuously |
| `000063` | Reads out the number of the extension you are calling from |

If you hear your own voice come back after a delay, audio is getting through both from the phone to MikoPBX and from MikoPBX to the phone. If the phone registers but you hear nothing, an RTP port is often blocked somewhere along the way ([Network interfaces: set addresses and NAT](../network/interfaces.md)).
