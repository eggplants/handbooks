# Contexts, extensions, and priorities

Open `extensions.conf` and you find headings like `[internal]` and lines like `exten => 600,1,Answer()`. If you can read these two forms, you can read most of a dialplan.

## Contexts: `[name]`

A context is the range that starts at `[name]` and runs to the next `[`. A context is a box that holds extensions, and the name written in `context=` of a phone's `endpoint` is the box where the processing for that phone starts. The `endpoint` sections of alice and bob have `context=internal`, so calls from the two are handled from `[internal]`.

`[general]` and `[globals]` are special names. `[general]` holds settings for the whole dialplan, and `[globals]` holds global variables. They are not used as boxes for extensions.

The reason for separate boxes is to change what a call can do depending on where it comes from. For example, if internal phones may call out over outside lines and calls arriving from outside lines may not, put the two in separate contexts.

## Extensions: a number and its steps

A line of the form `exten => number,priority,application(arguments)` inside a context is one line of an extension. The number can be digits, a fixed name such as `s`, `i`, `t`, or `h`, or a number pattern (covered in [Pattern matching](patterns.md)).

## Priorities: the order of execution

Lines with the same number are executed in order from the lowest priority. Priorities start at 1. Instead of writing a number, you can use the following three forms.

- `n`: the number after that of the previous line (next)
- `same =>`: an extension with the same number as the previous line (the `exten => 600,` at the start of the line is not repeated)
- `n(name)`: give the next number a name (a label). It is used later as the destination of `Goto()`

The following three all describe the same steps.

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
exten => 600,2,Playback(hello-world)
exten => 600,3,Hangup()

exten => 601,1,Answer()
exten => 601,n,Playback(hello-world)
exten => 601,n,Hangup()

exten => 602,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '600' =>          1. Answer()                                   [extensions.conf:3]
                    2. Playback(hello-world)                      [extensions.conf:4]
                    3. Hangup()                                   [extensions.conf:5]
  '601' =>          1. Answer()                                   [extensions.conf:7]
                    2. Playback(hello-world)                      [extensions.conf:8]
                    3. Hangup()                                   [extensions.conf:9]
  '602' =>          1. Answer()                                   [extensions.conf:11]
                    2. Playback(hello-world)                      [extensions.conf:12]
                    3. Hangup()                                   [extensions.conf:13]

-= 3 extensions (9 priorities) in 1 context. =-
```

`dialplan show` prints the loaded dialplan. Both `n` and `same` were expanded into numeric priorities, and the three extensions came out in the same form. `[extensions.conf:3]` at the right end of a line is the file and the line number where the line was written. With `n`, you do not have to renumber the following lines when you insert a line in the middle. An ordinary dialplan is written as a combination of `exten => number,1,...` and `same => n,...`.

## Application arguments

The arguments of an application are separated by commas. You can look up which arguments an application takes from the CLI.

```console
$ asterisk -rx 'core show application Hangup' | head -n 14

  -= Info about Application 'Hangup' =-

[Synopsis]
Hang up the calling channel.

[Provided By]
builtin

[Since]
13.8.0

[Description]
This application will hang up the calling channel.
```

`core show application <name>` prints the description of an application and the list of its arguments. `core show applications` lists every application. Functions can be looked up in the same way with `core show function` and `core show functions`.

## When a number is not found

When someone dials a number that is not in the dialplan, Asterisk rejects the call on the grounds that the context has no such number.

```console
$ grep -E 'rejected|WARNING|NOTICE' /var/log/asterisk/full | cut -c1-170
[Dec  7 12:53:28] NOTICE[49856] res_pjsip_session.c:  alice: Call (UDP:192.168.50.31:5060) to extension '999' rejected because extension not found in context 'internal'.
```

The log shows `extension not found in context 'internal'`. The phone receives `404`. **When a mistake in the dialplan makes a number impossible to find, this log tells you which context was searched.** If the context searched is not the one you expected, suspect `context=` in `pjsip.conf`.
