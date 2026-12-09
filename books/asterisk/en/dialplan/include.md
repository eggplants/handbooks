# `include`: combine contexts

You want the `600` prompt to be usable from every extension. But if you split contexts by department, you end up writing the same `exten => 600,...` once per department. If you write the common part in a separate context and pull it in with `include`, you write it in just one place.

## `include =>`: pull in another context

```ini
; /etc/asterisk/extensions.conf
[services]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
exten => 601,1,NoOp(601 in services)

[internal]
include => services
exten => 200,1,Dial(PJSIP/bob,20)
exten => 601,1,NoOp(601 in internal)
```

With `include => services` in `[internal]`, a call that enters `[internal]` is looked up in `[services]` when `[internal]` does not have the number.

```console
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '200' =>          1. Dial(PJSIP/bob,20)                         [extensions.conf:10]
  '300' =>          hint: PJSIP/carol                             [res_pjsip_config_wizard]
                    1. Dial(PJSIP/carol)                          [res_pjsip_config_wizard]
  '601' =>          1. NoOp(601 in internal)                      [extensions.conf:11]
  Include =>        'services'                                    [pbx_config]

-= 3 extensions (4 priorities) in 1 context. =-
```

The line `Include => 'services'` shows the inclusion. The numbers of the included context are not expanded in `dialplan show internal`.

## Search order

The numbers of the context itself are searched first. If nothing is found, the contexts pulled in with `include` are searched in the order written. `601` is in both `[internal]` and `[services]`.

```console
$ grep -E 'Executing' /var/log/asterisk/full
[Dec  7 13:00:54] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 13:00:54] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000000", "hello-world") in new stack
[Dec  7 13:00:55] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
[Dec  7 13:00:57] VERBOSE[51791][C-00000002] pbx.c: Executing [601@internal:1] NoOp("PJSIP/alice-00000001", "601 in internal") in new stack
```

For `600` the line in `[services]` was executed, and for `601` the line in `[internal]`. **When the same number is in both, the line in the context itself hides the line in the included one.** To make a number in the shared `[services]` behave differently for one department only, write the same number again in the context of that department.

## How to use it

Use `include` to combine contexts as units of permission. For example, to separate the extensions that can call outside lines from those that cannot, set things up as follows.

```ini
; An example layout (not run)
[services]
; Prompts that everyone uses

[outbound]
; Calls to outside lines

[internal-basic]
include => services

[internal-full]
include => services
include => outbound
```

Specify `internal-basic` or `internal-full` in `context=` of the `endpoint`. Only the phones allowed to call outside lines enter `internal-full`. The chapter on outside lines also uses this layout of separate contexts joined with `include` ([Outbound and inbound calls](../trunks/routing.md)).
