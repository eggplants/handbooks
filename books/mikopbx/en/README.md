# Introduction

Picture a company of about ten people that needs a phone system. Calls to the main number should be answered by a few of them. Outside business hours, callers should hear a recorded announcement, and calls for people away from their desks should be forwarded to their mobile phones. Asterisk provides all of these PBX features, but even adding a single extension means rewriting `pjsip.conf` and `extensions.conf`. If only one person can read the configuration files, no one can add an extension on the day that person is off.

![Left: Asterisk, configured by writing files by hand. Right: MikoPBX, configured through forms in a browser.](images/before-after.svg)

MikoPBX is a PBX (private branch exchange) built around Asterisk, with a web interface for configuring it in a browser. You set up extensions, call routing, voice prompts, and call recording and history in forms on the screen, and MikoPBX generates the Asterisk configuration files from them.

## Audience

This book is for administrators and developers who want to set up an office phone system themselves. You can follow it if you have started a container with Docker and know the basics of IP addresses and ports. SIP and Asterisk terms are explained where they first appear.

## Version

The explanations and examples in this book are based on MikoPBX 2026.9.5, released on November 20, 2026. The version you are running appears at the bottom right of the web interface. If you run MikoPBX in a container, `docker exec mikopbx cat /etc/version` also shows it.

## Conventions

Command lines start with `$` to set them apart from their output. MikoPBX runs in a Docker container named `mikopbx`, and the URL of the web interface is `http://127.0.0.1:8080`.

```console
$ docker exec mikopbx cat /etc/version
2026.9.5
```

The web interface is shown in English. Menu and field names are written as they appear on the screen, in quotation marks, like "Extensions". The company in the examples is the fictional `acme`, and its employees are Alice and Bob.

## Reading this book

Start with [Installing MikoPBX](intro/install.md) in Part 1 to launch the container, then follow the chapter [Basic usage](basics/README.md) until you have created two extensions and made a call between them. That is enough to get a picture of MikoPBX as a whole. Part 2 follows the order of the menus in the web interface, so you can look up the section for the screen you want to configure. Part 3 collects practical examples of operating MikoPBX from the command line.
