# System file customization: adjust the generated configuration

You look everywhere on the screen and there is no field for the setting you want. Adding one line to an Asterisk configuration file would do it, but MikoPBX generates the files in `/etc/asterisk/`, and anything you rewrite there is overwritten at the next generation. "System file customization" is the screen for modifying the result of this generation in a defined way.

Open "System file customization" in the menu and a list of the files you can modify appears. The list includes the configuration files in `/etc/asterisk/`, `/etc/hosts`, the Fail2Ban configuration, and the crontab of `root`, among others.

## Choose how to modify a file

When you choose a file, a form opens. Choose how to modify it with "Mode".

![The system file form. The three tabs at the bottom switch between the original generated content, the content you write, and the content after your changes are applied](../images/screen-custom-file-form.png)

| Mode (as shown on the screen) | Behavior |
|---|---|
| Do not change | Does nothing. The generated content is used as it is |
| Append to end of file | Adds what you wrote to the end of the generated content |
| Replace completely | Discards the generated content and replaces the whole file with what you wrote |
| Process with script | Runs the shell script you wrote every time the file is generated. The script receives the path of the generated file as its first argument and rewrites its content |

The lower part of the form has three tabs, and you can switch between the original generated content, the content you write, and the content after it is applied.

"Process with script" is for when you want to rewrite only part of the generated content, with `sed` or the like.

Most needs are met by "Append to end of file". If you choose "Replace completely", everything MikoPBX would have written to that file is lost. **If you set `pjsip.conf` or `extensions.conf` to "Replace completely", employees and routes that you add on the screen afterward no longer appear in the file.** It is safe to limit replacement to files for which MikoPBX generates little content.

## Example: add a name to `/etc/hosts`

Sometimes you want a host name that is not registered in DNS to resolve only inside MikoPBX. Choose `/etc/hosts`, set the mode to "Append to end of file", and write the following line.

```text
172.17.0.6 sip.example.com
```

When you save, the line is added to the end of `/etc/hosts` inside the container.

```console
$ docker exec mikopbx tail -1 /etc/hosts
172.17.0.6 sip.example.com
```

Unlike rewriting the file directly with `docker exec`, this content is stored in the settings database, so it survives recreating the container.

**Asterisk reads `/etc/hosts` only when it starts.** When you add a name that Asterisk resolves, such as a provider's address, restart MikoPBX, or restart Asterisk with `docker exec mikopbx asterisk -rx 'core restart now'`. Restarting drops calls in progress.

## Entry points for adding to the dialplan

When you add custom processing to `extensions.conf`, use the entry points that MikoPBX provides and you do not have to replace the generated content. At key points, the generated dialplan calls a context with a fixed name if one exists.

| Context name | When it is called |
|---|---|
| `all-outgoing-custom` | Just before placing a call on an outside line. Common to all providers |
| `<provider ID>-outgoing-custom` | Just before placing a call through that provider |
| `outgoing-custom` | When the dialed number is found not to be an extension, before the outgoing routes are checked |

As an example, choose `extensions.conf`, set the mode to "Append to end of file", and write the following.

```ini
[all-outgoing-custom]
exten => _X!,1,NoOp(acme outgoing hook: ${EXTEN})
	same => n,Return()
```

When you place a call on an outside line, a record that this context was called is left in Asterisk's verbose log.

```console
$ docker exec mikopbx grep 'acme outgoing hook' /storage/usbdisk1/mikopbx/log/asterisk/verbose | tail -1
[2026-12-03 22:30:36] VERBOSE[237018][C-00000004] pbx.c: Executing [9501@all-outgoing-custom:1] NoOp("PJSIP/204-00000007", "acme outgoing hook: 9501") in new stack
```

`NoOp` is a command that does nothing, so this example only confirms that the context was called. In practice you would use this place to change the caller ID, or to stop calls to certain numbers. End the context with `Return()`.

If you only want to assign processing to a single number, a dialplan application is easier ([Dialplan applications: attach custom logic to a number](../modules/dialplan-applications.md)).
