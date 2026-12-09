# Starting Asterisk and checking that it works

After `make install` finishes, Asterisk is still not running. Whose privileges does it start with, and how do you check that it is running? This section goes from starting Asterisk to checking it from the CLI.

## `asterisk`: start Asterisk

`asterisk` without arguments starts running in the background as a daemon. Even when root runs it, it drops its privileges to the user given by `runuser` and `rungroup` in `asterisk.conf`. In the sample `asterisk.conf`, these two lines are commented out. To limit the damage if Asterisk is attacked from outside, create an `asterisk` user and uncomment them.

```ini
; /etc/asterisk/asterisk.conf
[options]
runuser = asterisk
rungroup = asterisk
```

Start Asterisk as follows and check the owner of the running process.

```console
$ asterisk -rx 'core stop now'
$ asterisk -rx 'core show uptime'
Unable to connect to remote asterisk (does /var/run/asterisk/asterisk.ctl exist?)
$ asterisk
$ asterisk -rx 'core waitfullybooted'
Unable to connect to remote asterisk (does /var/run/asterisk/asterisk.ctl exist?)
$ ps -o user=,args= -C asterisk
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk [asterisk] <defunct>
asterisk asterisk
```

If you try to connect with `-rx` to an Asterisk that is not running, you are told that the control socket `/var/run/asterisk/asterisk.ctl` does not exist. **This message appears not only when Asterisk is not running, but also when the user running the CLI has no permission to open the socket.** In the second case, check the Asterisk process with `ps`. If it is running and you still cannot connect, suspect the permissions.

### Startup options

| Option | Meaning |
|---|---|
| `-f` | Stay in the foreground instead of moving to the background. Use it under something that supervises the process, such as a container or systemd |
| `-c` | Show the CLI on the terminal that started Asterisk. Runs in the foreground |
| `-U <user>`, `-G <group>` | The user and group to drop privileges to. They take the place of `runuser` and `rungroup` in `asterisk.conf` |
| `-C <file>` | Use a different location for `asterisk.conf` |
| `-v` | Make the output more verbose. The more times it is repeated, as in `-vvv`, the more verbose |
| `-m` | Turn off debug messages and output to the console |

`asterisk -h` lists all the options.

### Running under systemd

`contrib/systemd/asterisk.service` in the source is an example of a systemd unit. It runs with `User=asterisk` and `Group=asterisk`, starts in the foreground with `ExecStart=/usr/sbin/asterisk -mqf -C /etc/asterisk/asterisk.conf`, and reloads the configuration with `ExecReload=/usr/sbin/asterisk -rx 'core reload'`. It uses `Type=notify`, so `libsystemd` is needed when you build Asterisk. On Debian-based and Red Hat-based systems, `make config` installs a startup script in `/etc/init.d`. The environment of this book is a container in which systemd does not run, so this part was not verified by running it.

## `asterisk -r`: connect to the CLI

Use `asterisk -r` to connect to a running Asterisk. Repeating `-v` makes the handling of calls scroll by (which number a call entered and which applications ran). `asterisk -rvvv` is the basic form for watching what Asterisk does.

Use `-x` to run just one command and return. The examples in this book are written this way.

```console
$ asterisk -rx 'core show version'
No such command 'core show version' (type 'core show help core' for other possible commands)
$ asterisk -rx 'core show uptime'
System uptime: 0 seconds
Last reload: 0 seconds
$ asterisk -rx 'core show settings' | head -n 12
No such command 'core show settings' (type 'core show help core' for other possible commands)
```

CLI commands can be completed with the Tab key. `core show help` lists the commands, and `core show help <command>` describes one command.

```console
$ asterisk -rx 'core show help core show uptime'
Usage: core show uptime [seconds]
       Shows Asterisk uptime information.
       The seconds word returns the uptime in seconds only.
```

### Frequently used commands

| Command | Meaning |
|---|---|
| `core show channels` | List the channels (calls) that exist now |
| `core set verbose <level>` | Change how detailed the information sent to the CLI is |
| `core reload` | Reread the configuration of every module |
| `module reload <module>` | Reread the configuration of one module only |
| `dialplan reload` | Reread only the dialplan |
| `core stop gracefully` | Stop accepting new calls and exit once every call in progress has ended |
| `core stop now` | Hang up the calls and exit at once |
| `core restart gracefully` | Under the same conditions as `core stop gracefully`, restart instead of exiting |

On a PBX in service, `core stop now` and `core restart now` cut off the people who are on a call. If you only want a configuration change to take effect, do not restart. Use `core reload`, or `module reload` for the module concerned.

## Checking that it works

Check the startup in three ways.

- `core show version` returns the version.
- `core show uptime` returns the uptime.
- `module show` lists the modules you expect.

Look at the log as well. Problems at startup (modules that could not be loaded, mistakes in configuration files) are recorded in `/var/log/asterisk/full`.

```console
$ grep -c . /var/log/asterisk/full
118
$ grep -E 'ERROR|WARNING' /var/log/asterisk/full | head -n 6
[Dec  7 12:39:43] ERROR[46072] res_config_ldap.c: No directory URL or host found.
[Dec  7 12:39:43] ERROR[46072] res_config_ldap.c: Cannot load LDAP RealTime driver.
[Dec  7 12:39:43] WARNING[46072] res_phoneprov.c: Unable to find a valid server address or name.
[Dec  7 12:39:43] WARNING[46072] loader.c: Some non-required modules failed to load.
[Dec  7 12:39:43] WARNING[46072] loader.c: Module 'res_adsi' has been loaded but may be removed in a future release.
[Dec  7 12:39:43] WARNING[46072] loader.c: Module 'app_adsiprog' has been loaded but may be removed in a future release.
```

When Asterisk starts with the unmodified sample configuration, modules you do not use (LDAP, phone provisioning, and others) decline to load because their configuration is incomplete, and they emit ERROR and WARNING messages. The sample configuration is there to explain the settings and is not meant to be run unchanged. After you write your own configuration, list the modules you do not need under `noload` in `modules.conf`, and the messages go away ([Modules: the units that add and remove features](../architecture/modules.md)).
