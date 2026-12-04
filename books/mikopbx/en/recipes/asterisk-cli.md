# Check registrations and calls with `asterisk -rx`

Open the web interface, follow the menu, and check the color of the status circle. Once is fine, but while you are setting up ten phones, you would rather type one line in a terminal and look at the result. You can send commands to the Asterisk inside MikoPBX with `asterisk -rx`.

```console
$ docker exec mikopbx asterisk -rx 'core show uptime'
System uptime: 21 minutes, 9 seconds
Last reload: 5 seconds
```

`-r` specifies connecting to the running Asterisk, and `-x` specifies running the command that follows once and then exiting. Here are commonly used commands, by what you want to find out.

## Whether phones are registered

```console
$ docker exec mikopbx asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  204/sip:204-0x55a6472678f0@172.17.0.4:33290    a4ee56be00 Avail         1.421
  Contact:  205/sip:205-0x5767103238f0@172.17.0.5:35681    8f484ee03d Avail         0.406

Objects found: 2
```

Only the phones that are registered are listed. If the extension you are looking for is missing, that phone has not registered. `RTT` is the round-trip time to the phone, and if it exceeds a few hundred milliseconds, suspect network delay.

To list the state of each extension, use `pjsip list endpoints`.

```console
$ docker exec mikopbx asterisk -rx 'pjsip list endpoints' | grep -E ' 20[4-6]/'
 Endpoint:  204/204                                              Not in use    0 of 1
 Endpoint:  205/205                                              Not in use    0 of 1
 Endpoint:  206/206                                              Not in use    0 of 1
```

`Not in use` means registered and not on a call, `In use` means on a call, and `Unavailable` means not registered. For one extension, MikoPBX creates definitions for TLS (`204-TLS`) and for WebSocket (`204-WS`) in addition to the normal connection, so if you do not narrow down with `grep`, one extension takes three lines.

## Whether the provider is connected

```console
$ docker exec mikopbx asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 SIP-TRUNK-FDB13588-REG/sip:sip.example.com:5060         SIP-TRUNK-FDB13588-REG-AUTH  Registered        (exp. 101s)

Objects found: 1
```

## Who is talking right now

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000003                                               205@internal-users:21            Up      Dial(PJSIP/205/sip:205-0x57671
PJSIP/205-00000004                                               (None)                           Up      AppDial((Outgoing Line))      
2 active channels
1 active call
2 calls processed
```

To confirm there are no calls before a restart, `core show channels count`, which prints only the counts, is handy.

## Who is in a queue

```console
$ docker exec mikopbx asterisk -rx 'queue show QUEUE-E3BF05D5'
QUEUE-E3BF05D5 has 0 calls (max unlimited) in 'linear' strategy (7s holdtime, 11s talktime), W:0, C:2, A:0, SL:0.0%, SL2:0.0% within 0s
   Members: 
      205 (Local/205@internal/n from hint:205@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 23 secs ago) (login was 92 secs ago)
      204 (Local/204@internal/n from hint:204@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 68 secs ago) (login was 92 secs ago)
   No Callers
```

## What happens when you dial a number

```console
$ docker exec mikopbx asterisk -rx 'dialplan show 2500@applications'
[ Context 'applications' created by 'pbx_config' ]
  '_2500' =>        1. Answer()                                   [extensions.conf:189]
                    2. Gosub(dial_answer,${EXTEN},1)              [extensions.conf:190]
                    3. Wait(1)                                    [extensions.conf:191]
                    4. SayDigits(${CALLERID(num)})                [extensions.conf:192]
                    5. Wait(3)                                    [extensions.conf:193]
                    6. Hangup()                                   [extensions.conf:194]

-= 1 extension (6 priorities) in 1 context. =-
```

If you pass "number@context" to `dialplan show`, the steps for that number are displayed. It is faster than reading the generated `extensions.conf`.

## Use it interactively

If you are going to check several times in a row, enter the Asterisk console.

```console
$ docker exec -it mikopbx asterisk -r
```

In the console, pressing Tab in the middle of a command shows candidates. To leave, type `exit`. **Commands that stop Asterisk, such as `core stop now`, can also be run from here.** Most commands for investigating contain `show` or `list`, so before you type anything else, make sure you know what will happen.

If color control characters mixed into the output make it hard to read, you can remove them by passing the result of `asterisk -rx` through `sed 's/\x1b\[[0-9;]*m//g'`.
