# Architecture

Connecting even one phone means touching several configuration files: `pjsip.conf`, `extensions.conf`, `rtp.conf`. That may feel like too many. Asterisk is not a monolithic program. It is made of a small core and a collection of modules, one per feature. The configuration files are many because each module reads its own.

![The structure of Asterisk in layers, from the bottom: the modules that provide features, the core that handles calls, and the entry points for controlling it from outside](../images/architecture-layers.svg)

The bottom layer is the modules. `chan_pjsip` handles communication with phones, `codec_*` converts audio, `format_*` reads and writes sound files, and `app_*` provides features such as voicemail and conference rooms. The middle layer is the core, which loads modules, parses configuration files, manages calls, and executes the dialplan. The top layer is the entry points for controlling the PBX from outside: the CLI, AMI, AGI, and ARI (Part 4 covers AMI, AGI, and ARI).

This build of Asterisk has 181 applications and 212 dialplan functions registered.

```console
$ asterisk -rx 'core show applications' | tail -n 1
    -= 181 Applications Registered =-
$ asterisk -rx 'core show functions' | tail -n 1
212 custom functions installed.
```

## Channels and bridges

When alice calls bob, what exists inside Asterisk?

The answer is two channels and one bridge. A channel is the communication path between Asterisk and one device (a phone, an outside line provider, or another PBX). One channel is created for alice's phone and one for bob's. A bridge is a container in which several channels share audio. When the call is established, the two channels enter one bridge, and the audio of each passes to the other.

![A channel connected to alice's phone and a channel connected to bob's phone, both inside one bridge](../images/channels-bridge.svg)

A bridge does not always hold two channels. In a conference room, one bridge holds as many channels as there are participants. Asterisk responds to "alice dialed 200" by having the channel execute an application such as `Dial()`, and when the other channel answers, `Dial()` puts the two channels into a bridge. `Dial()` is used in [Dialplan basics](../dialplan/README.md) in Part 2.

## The dialplan and applications

An incoming channel executes a sequence of steps decided in advance. That sequence is the dialplan. You write the dialplan as a series of applications to call in order for each number (extension). An application is a single operation on a call, such as `Answer()` (answer the call), `Playback()` (play a sound), or `Dial()` (ring the other party).

When a phone calls "200", all Asterisk does is find the sequence of steps for 200 in the dialplan and execute it in order. Voicemail and conference rooms are also called as one application in the sequence.
