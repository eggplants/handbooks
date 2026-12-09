# Introduction

Phones sit on the desks of an office. To call the extension at the next desk, you dial its number. To call outside, you put a 0 in front. Calls for someone who is away from their desk go to voicemail. You want to decide this behavior yourself, by editing the configuration files inside the box.

Asterisk is the tool for that. It is an open source PBX that sits between the phones and the outside lines and connects each call where and how the configuration files say. With a running Asterisk at hand, this book explains in order how to connect phones, write a dialplan, build voicemail and queues, integrate with databases and external programs, and what to watch for in operation.

## Audience

This book assumes that you can edit configuration files and run services from the Linux command line. You need no knowledge of telephony or SIP. Terms are explained where they first appear.

## Version

The explanations and examples in this book are based on Asterisk 24.0.0, released on November 5, 2026. Asterisk 24 is an LTS (long-term support) series. Check your version with `asterisk -V`.

## Environment for the examples

Every example was produced by running it in Docker containers.

| Role | Details |
|---|---|
| PBX | The container `pbx`: Debian 13 (trixie) with 24.0.0 built from source and installed. `make samples` put the sample configuration files in place |
| Outside line provider | A second Asterisk (`itsp`) that stands in for the provider |
| Phones | The softphone baresip, running in three containers (`alice`, `bob`, and `carol`). Commands drive it to place calls, answer them, and press keys |

No physical IP phones and no real outside lines were used. The small differences that real phones show (the quirks of each model) and the actual behavior of providers are therefore not verified. Where something was not verified, the page says that it was not verified by running it.

## Conventions

Command lines start with `$` to set them apart from their output. The users in the examples are `alice`, `bob`, and `carol`. The fictional company is `acme`, and the host is `example.com`.

```console
$ asterisk -rx 'core show uptime'
System uptime: 22 seconds
Last reload: 22 seconds
```

`asterisk -rx '...'` runs one Asterisk CLI command from the shell. The same commands work in the interactive console that `asterisk -r` opens.

## Reading this book

If this is your first time with Asterisk, read from Part 1 in order. It is a single path to the point where a phone rings.

- Part 1 ([Overview](intro/README.md), [Architecture](architecture/README.md), and [Installing Asterisk](install/README.md)) covers what Asterisk is, how it is put together, and how to build it from source and start it.
- Part 2 ([Connecting phones](pjsip/README.md), [Certificates and encryption](secure/README.md), [Dialplan basics](dialplan/README.md), and [Connecting to outside lines](trunks/README.md)) takes you as far as connecting phones and making calls between extensions and over outside lines.
- Part 3 builds the PBX features one at a time: [Voicemail](voicemail/README.md), [Language and regional settings](i18n/README.md), [More about the dialplan](dialplan-advanced/README.md), [Hold, parking, paging, and conferences](features/README.md), [Queues](queues/README.md), [Device states](device-states/README.md), and [Auto attendant](auto-attendant/README.md).
- Part 4 is about integrating with external systems. It covers [Database integration](database/README.md), [Introduction to IVR](ivr/README.md), [Call files and AMI](ami/README.md), [AGI](agi/README.md), [ARI](ari/README.md), and [WebRTC](webrtc/README.md).
- Part 5 is about operations and covers [Logs and call records](logging/README.md) and [Security](security/README.md).
- The appendix holds [Migrating from older versions](appendix/migration.md), [Configuration files](appendix/config-files.md), and [CLI command quick reference](appendix/cli.md).

If you already run a PBX, you can start from whichever chapter you need. When a configuration example you found on the web does not work, [Migrating from older versions](appendix/migration.md) in the appendix can point you to the cause. If you are responsible for a PBX that is exposed to the outside, read the chapter [Security](security/README.md) after Part 2.
