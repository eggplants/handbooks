# Summary

- [Introduction](README.md)

## Part 1: Introduction

- [Overview](intro/README.md)
  - [What MikoPBX is](intro/what-is-mikopbx.md)
  - [System requirements](intro/requirements.md)
  - [Installing MikoPBX](intro/install.md)
- [Basic usage](basics/README.md)
  - [Log in to the web interface](basics/login.md)
  - [Create extensions and make a call](basics/first-call.md)
  - [Check the result in the call history](basics/check-cdr.md)

## Part 2: Using MikoPBX

- [Telephony](telephony/README.md)
  - [Extensions: set up numbers and forwarding](telephony/employees.md)
  - [Call queues: let several people answer calls](telephony/call-queues.md)
  - [IVR menu: route calls with voice prompts](telephony/ivr-menu.md)
  - [Conferences: create a conference room](telephony/conference-rooms.md)
  - [Sound files: register audio and music on hold](telephony/sound-files.md)
  - [Call history: look up records and recordings](telephony/cdr.md)
- [Routing](routing/README.md)
  - [Telephony providers: connect to outside lines](routing/providers.md)
  - [Incoming routes: route calls that arrive on outside lines](routing/incoming-routes.md)
  - [Outgoing routes: route calls to outside lines](routing/outbound-routes.md)
  - [Off-work times: switch incoming calls at night and on holidays](routing/off-work-times.md)
- [Modules](modules/README.md)
  - [Module marketplace: add features](modules/marketplace.md)
  - [Dialplan applications: attach custom logic to a number](modules/dialplan-applications.md)
- [Network and Firewall](network/README.md)
  - [Network interfaces: set addresses and NAT](network/interfaces.md)
  - [Network firewall: allow traffic subnet by subnet](network/firewall.md)
  - [Intrusion protection: block brute-force attempts](network/fail2ban.md)
- [System](system/README.md)
  - [General settings: set PBX-wide defaults](system/general-settings.md)
  - [Date and time: time zone and clock synchronization](system/time-settings.md)
  - [Mail and notifications: report missed calls](system/mail-settings.md)
  - [AMI and ARI: control Asterisk from external programs](system/ami-ari.md)
  - [System file customization: adjust the generated configuration](system/custom-files.md)
  - [API keys: call the REST API](system/api-keys.md)
- [Maintenance](maintenance/README.md)
  - [PBX update: replace the image](maintenance/update.md)
  - [System logs: find the cause of a problem](maintenance/system-logs.md)
  - [Storage: where recordings live and how long they are kept](maintenance/storage.md)
  - [Restart and shutdown](maintenance/restart.md)
  - [Backup: save the settings and data](maintenance/backup.md)

## Part 3: Recipes

- [Register employees in bulk with `curl` and `jq`](recipes/bulk-employees.md)
- [Check registrations and calls with `asterisk -rx`](recipes/asterisk-cli.md)
- [Follow SIP exchanges with `sngrep`](recipes/sngrep.md)
- [If you forget the web interface password](recipes/password-reset.md)
- [Start MikoPBX with different ports](recipes/ports.md)

## Appendix

- [Environment variables](appendix/env.md)
- [Ports used](appendix/ports.md)
- [Directory layout](appendix/directories.md)
