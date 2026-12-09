# CLI command quick reference

You use the CLI in the interactive console that `asterisk -r` opens, or one command at a time with `asterisk -rx 'command'`. The commands used in this book are listed here by purpose. `core show help command` shows how to use a command.

## Viewing state

| Command | Meaning |
|---|---|
| `core show version` | The version |
| `core show uptime` | The time since startup |
| `core show channels` | The channels in a call |
| `core show channel channel-name` | Detailed information about a channel (including its variables) |
| `core show calls` | The number of calls |
| `core show settings` | The overall settings |
| `core show codecs` | The codecs available |
| `bridge show all` | The list of bridges |
| `core show hints` | The list of hints ([Hints and extension states](../device-states/hints.md)) |

## Help and looking things up

| Command | Meaning |
|---|---|
| `core show help phrase` | Help for commands |
| `core show applications` / `core show application name` | The list of dialplan applications, and the details of one |
| `core show functions` / `core show function name` | The list of dialplan functions, and the details of one |
| `module show like string` | Search for modules |

## Applying configuration, and modules

| Command | Meaning |
|---|---|
| `core reload` | Reread all the configuration |
| `module reload module-name` | Reread the configuration of that module |
| `module load` / `module unload` | Load and unload a module |
| `dialplan reload` | Reread `extensions.conf` |
| `dialplan show [extension@context]` | Display the dialplan |
| `logger reload` / `logger rotate` | Reread the log configuration, and rotate the logs |

## PJSIP: phones and outside lines

| Command | Meaning |
|---|---|
| `pjsip show endpoints` / `pjsip show endpoint name` | The list of endpoints, and the details of one |
| `pjsip show contacts` | The registered locations |
| `pjsip show aors` / `pjsip show auths` | The lists of AORs and of auths |
| `pjsip show registrations` | The state of the registrations with outside lines |
| `pjsip show transports` | The list of `transport` objects |
| `pjsip show channelstats` | RTP statistics of the calls in progress |
| `pjsip set logger on` | Write SIP messages to the log |

## Operating on calls

| Command | Meaning |
|---|---|
| `channel originate` | Originate a call |
| `channel request hangup channel-name` | Hang up a channel |
| `confbridge list` | The list of conference rooms |
| `queue show` | The state of the queues |
| `queue add member` / `queue remove member` | Add and remove queue members |
| `parking show` | The state of parking |

## Data

| Command | Meaning |
|---|---|
| `database show` / `database get` / `database put` / `database del` | AstDB operations ([AstDB: the built-in database](../dialplan-advanced/astdb.md)) |
| `voicemail show users` | The list of voicemail mailboxes |
| `devstate list` | The states of custom devices |
| `odbc show` | ODBC connections |

## External integration and records

| Command | Meaning |
|---|---|
| `manager show users` | AMI users |
| `http show status` | The built-in HTTP server |
| `ari show apps` | The registered ARI applications |
| `agi set debug on` | Write the AGI exchange to the log |
| `cdr show status` / `cel show status` | The state of CDR and CEL |
| `rtp set debug on` | RTP debug output |

**`core stop now` hangs up every channel in a call and stops.** To stop after waiting for the calls to end, use `core stop gracefully`. In the same way, `core restart gracefully` accepts no new calls, waits for the calls to end, and restarts.
