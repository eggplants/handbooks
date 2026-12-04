# Directory layout

When you investigate a problem or take a backup, knowing what is where keeps you from getting lost. The main locations inside the container are listed here, divided into what persists and what is recreated.

## What lives on the volumes and persists

```text
/cf
├── conf
│   └── mikopbx.db                The settings database
└── private

/storage/usbdisk1/mikopbx
├── astlogs/asterisk              The call history database (cdr.db)
├── astspool
│   ├── monitor                   Call recordings. Split into year/month/day/hour directories
│   └── voicemail                 Voicemail
├── media
│   ├── custom                    Registered audio files
│   ├── moh                       Music on hold
│   └── avatars                   Employee images
├── custom_modules                Installed modules
├── log                           Logs
│   ├── asterisk                  messages, verbose, security_log
│   ├── system                    messages
│   ├── nginx                     access.log, error.log
│   └── fail2ban                  fail2ban.log
├── fail2ban                      Records of blocks
├── backup
├── persistence
└── tmp                           Temporary files
```

The name `usbdisk1` under `/storage` is a remnant of the design in which a disk for recordings is attached on a physical machine. The same location is used under Docker.

## What is part of the image and resets when the container is recreated

| Location | Contents |
|---|---|
| `/etc/asterisk/` | Asterisk configuration files. Generated at startup and when settings are saved |
| `/usr/www/` | The MikoPBX main program |
| `/offload/asterisk/sounds/` | The system audio. Split into directories by language (`en-en`, `ja-jp`, and so on) |
| `/etc/rc/console_menu` | The console menu |
| `/etc/version` | The MikoPBX version |

If you rewrite these directly, the changes are lost when the container is recreated. The files in `/etc/asterisk/` are regenerated even when you merely save settings. Make the changes you want to keep in "System file customization" in the web interface ([System file customization: adjust the generated configuration](../system/custom-files.md)).

## Look at the database directly

The settings database is SQLite, and you can read it with `sqlite3` inside the container. Use it when you want to check values that the web interface and the API do not show.

```console
$ docker exec mikopbx sqlite3 /cf/conf/mikopbx.db \
    "select key, value from m_PbxSettings where key in ('Name', 'PBXTimezone', 'WebAdminLanguage', 'SSHPort')"
Name|acme-pbx
PBXTimezone|Asia/Tokyo
SSHPort|2222
WebAdminLanguage|ja
```

**Rewriting the database directly is not recommended.** MikoPBX regenerates the configuration files when a save comes from the screen or the API. If you rewrite only the database, a mismatch with the configuration files remains. Make changes through the web interface or the REST API.
