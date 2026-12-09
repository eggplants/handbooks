# Overview

Suppose an office has ten phones and a single contracted line to the outside. You want one extension to ring another when someone just dials its number. You want every phone to use the same line for outside calls. And you want calls for people away from their desks to go to voicemail.

Each of these is a decision about which call to connect, where, and how. That job used to belong to a dedicated machine, the private branch exchange (PBX). Asterisk is a tool for building that PBX in software. It runs on Linux, sits between IP phones (SIP phones) and the outside line provider, and connects calls as its configuration files say.

![A setup where each phone connects directly to an outside line, compared with one where Asterisk sits between the phones and the outside line](../images/pbx-overview.svg)

In the setup on the left, each phone has its own contract with the outside line provider. In the one on the right, the phones deal only with Asterisk, and Asterisk holds the one contract with the provider. Calls between extensions do not pass through the provider; they stay inside Asterisk. Features such as voicemail and conference rooms also live in Asterisk, not in the phones.
