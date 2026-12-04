# What MikoPBX is

MikoPBX is open-source software for running an Asterisk-based PBX that you configure from a browser. Alexey Portnov and Nikolay Beketov started its development, and it continues today in [mikopbx/Core](https://github.com/mikopbx/Core). The web interface and the configuration generator are written in PHP (the Phalcon framework), and the license is GPL-3.0-or-later.

It is distributed in three forms. The first is a small Linux distribution that runs only MikoPBX; you install the ISO image on a physical machine or a virtual machine. The second is a Docker image, and the third is an image for clouds such as AWS and Google Cloud. This book uses the Docker image.

## Settings live in a database, and configuration files are generated

What you save in the web interface goes into a SQLite database (`/cf/conf/mikopbx.db`). MikoPBX writes the configuration files in `/etc/asterisk/` from that content. For example, if you create the employee Alice at extension 204 in the web interface, the following definition appears in `pjsip.conf`.

```console
$ docker exec mikopbx grep -A5 '^\[204\](endpoint-auto)' /etc/asterisk/pjsip.conf
[204](endpoint-auto)
callerid = Alice <204>
aors = 204
auth = 204-AUTH
outbound_auth = 204-AUTH
dtmf_mode = auto
```

**If you edit the files in `/etc/asterisk/` directly, the next time the configuration is generated your changes are overwritten.** To change the generated content, use "System file customization" in the web interface ([System file customization: adjust the generated configuration](../system/custom-files.md)).

## What runs alongside

Inside the MikoPBX container, the following programs run in addition to Asterisk.

| Program | Role |
|---|---|
| Asterisk | Connects the calls. Uses PJSIP for SIP |
| Nginx and PHP-FPM | Serve the web interface and the REST API |
| Redis | Holds the cache and the sessions |
| Beanstalkd | Hands jobs such as applying settings to background workers |
| Fail2Ban | Detects addresses that keep failing authentication and blocks them |
| monit | Watches the programs above and restarts any that have stopped |

MikoPBX configures and starts all of them, so you do not need to configure any of them yourself. You will see their names when you investigate a problem, so knowing their roles is enough.

## What you can do

The basic features are free to use. This book covers the following.

- Extensions, and forwarding when someone is away ([Extensions: set up numbers and forwarding](../telephony/employees.md))
- Queues that let several people answer calls, and routing by voice prompts ([Telephony](../telephony/README.md))
- Connecting to outside lines, and routing incoming and outgoing calls ([Routing](../routing/README.md))
- Call recording and history ([Call history: look up records and recordings](../telephony/cdr.md))
- Access restrictions, and blocking brute-force attempts ([Network and Firewall](../network/README.md))
- A REST API for control from external programs ([API keys: call the REST API](../system/api-keys.md))

You can also add features by installing modules. Some modules are free and some are paid, and you install them from the marketplace in the web interface ([Module marketplace: add features](../modules/marketplace.md)).
