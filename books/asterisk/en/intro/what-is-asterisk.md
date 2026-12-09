# What Asterisk is

Asterisk is an open source telephony platform that implements the functions of a telephone exchange (PBX) in software. It is developed at [asterisk/asterisk](https://github.com/asterisk/asterisk), written in C, and licensed under the GNU General Public License version 2.

## History

Mark Spencer started writing Asterisk in 1999. At the time he ran a Linux support business (Linux Support Services), and he is said to have decided to write his own telephone exchange because the one the company needed was expensive. Linux Support Services changed its name to Digium in 2001. Sangoma Technologies has developed Asterisk since 2018, and the copyright notices also name Sangoma (sources: the history page of the official documentation and `README.md` in the source).

## License

The `LICENSE` file shipped with the source sets out three points in addition to GPL version 2.

- An organization that does not want the GPL can negotiate a separate license with Sangoma.
- Sangoma considers that applications which control Asterisk from outside through the three management protocols AMI, AGI, and ARI do not have to follow the GPL. The file also states a permission: even if a court were to decide otherwise, these protocols may be used by applications published under any license.
- The name "Asterisk" and its logo are trademarks of Sangoma US Inc, and uses beyond simple redistribution of the source code must follow the trademark policy.

The treatment of the three protocols matters when you think about controlling the PBX from external programs. Part 4 of this book describes how to use them.

## What it can do

The most basic job is to let phones register as extensions and to connect calls between extensions and with outside lines. On top of that, features like the following are available as modules.

- Voicemail, conference rooms, call hold and parking, and announcements to many phones at once (paging)
- Queues that hand incoming calls to several agents in turn
- An auto attendant (IVR) that branches on voice prompts
- Call detail records (CDR) and database integration
- Interfaces for controlling the PBX from external programs (AMI, AGI, and ARI)
- WebRTC support, which turns a browser into a phone

Asterisk provides the parts for combining these. How they are combined is written in a configuration called the dialplan. Using Asterisk as a PBX takes three kinds of configuration: the configuration that connects phones, the dialplan, and the configuration of the features you need. This book explains them in that order.

## Asterisk as a product

Many PBX products are based on Asterisk. FreePBX and Issabel, for example, put a web administration interface over Asterisk. Because you configure them on the screen, they are quick to deploy. On the other hand, settings that the product's screens do not offer are hard to reach. This book describes how to configure Asterisk itself directly. Even if you use a product's interface, what runs behind it is the configuration files and commands described here.

## Trying it

Before moving on to installation, here is the shortest way to ask the Asterisk at hand what it is.

```console
$ asterisk -V
Asterisk 24.0.0
$ asterisk -rx 'core show version'
Asterisk 24.0.0 built by root @ buildkitsandbox on a x86_64 running Linux on 2026-12-06 23:23:09 UTC
```

`asterisk -V` prints the version of the executable and exits. `asterisk -rx '<command>'` connects to the running Asterisk and runs one command. The examples in this book call the Asterisk CLI in this form. [Starting Asterisk and checking that it works](../install/start.md) describes the CLI in detail.
