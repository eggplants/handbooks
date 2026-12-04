# `gpgconf` and `gpg-connect-agent`: control the daemons

If you only use `gpg`, you are not aware of the daemons running in the background. You use `gpgconf` and `gpg-connect-agent` when you want a configuration change to take effect, want to stop a daemon that has stopped responding, or want to know where keys are stored.

## `gpgconf --list-dirs`: find where files and sockets are

```console
$ gpgconf --list-dirs
sysconfdir:/usr/local/etc/gnupg
bindir:/usr/local/bin
libexecdir:/usr/local/libexec
libdir:/usr/local/lib/gnupg
datadir:/usr/local/share/gnupg
localedir:/usr/local/share/locale
socketdir:/home/alice/.gnupg
dirmngr-socket:/home/alice/.gnupg/S.dirmngr
keyboxd-socket:/home/alice/.gnupg/S.keyboxd
agent-ssh-socket:/home/alice/.gnupg/S.gpg-agent.ssh
agent-extra-socket:/home/alice/.gnupg/S.gpg-agent.extra
agent-browser-socket:/home/alice/.gnupg/S.gpg-agent.browser
agent-socket:/home/alice/.gnupg/S.gpg-agent
homedir:/home/alice/.gnupg
```

`homedir` is the home directory where configuration and data are kept, and the `socket` entries such as `agent-socket` are the Unix domain sockets used to communicate with the daemons. If you name just one item, as in `gpgconf --list-dirs homedir`, only the value is printed.

```console
$ gpgconf --list-dirs homedir
/home/alice/.gnupg
```

## `gpgconf --kill` / `--launch` / `--reload`: control the daemons

| Command | Action |
|---|---|
| `gpgconf --kill gpg-agent` | Stops `gpg-agent` |
| `gpgconf --launch gpg-agent` | Starts `gpg-agent` if it is not running |
| `gpgconf --reload gpg-agent` | Makes it reread its configuration files. Remembered passphrases are also cleared |
| `gpgconf --kill all` | Stops all daemons |

After you edit `gpg-agent.conf`, `--reload` is often enough. A setting that is read only at startup, such as `enable-ssh-support`, requires you to run `--kill` once and let the daemon restart the next time it is used.

```console
$ pgrep -a gpg-agent
17876 gpg-agent --homedir /home/alice/.gnupg --daemon
$ gpgconf --kill gpg-agent
$ pgrep -a gpg-agent; echo "exit code: $?"
exit code: 1
$ gpgconf --launch gpg-agent
$ pgrep -a gpg-agent
17888 gpg-agent --homedir /home/alice/.gnupg --daemon
```

## `gpgconf --list-options`: find the options you can set

```console
$ gpgconf --list-options gpg-agent | cut -d: -f1 | head -12
Monitor
verbose
quiet
debug-level
log-file
Configuration
disable-scdaemon
enable-ssh-support
ssh-fingerprint-digest
enable-putty-support
faked-system-time
Security
```

You can list the options that can be set for each component. The first field of the output is the option name.

## `gpg-connect-agent`: talk to `gpg-agent` directly

`gpg-connect-agent` is a tool that sends commands to `gpg-agent` and reads the responses. You pass the commands as arguments and end with `/bye`.

```console
$ gpg-connect-agent 'getinfo version' /bye
D 2.5.24
OK
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO 3798508E77B7D8C271611279B525E9F9EAADE24E D - - - C - - -
S KEYINFO 10132C926DE5ACD087831BE8A378803ED132EA67 D - - - C - - -
OK
```

A response that ends with `OK` shows that the command succeeded. If `gpg-agent` is not running, `gpg-connect-agent` starts it.

```console
$ gpg-connect-agent 'help' /bye | head -8
# NOP
# CANCEL
# OPTION
# BYE
# AUTH
# RESET
# END
# HELP
```
