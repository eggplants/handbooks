# Environment variables

If you pass environment variables when you create the container, you can decide settings without opening the web interface. When MikoPBX finds an environment variable whose name corresponds to a setting key, it writes its value to the settings database.

Environment variables are read at every startup and overwrite the values in the database. They take effect from the startup after the one in which they were written ([Start MikoPBX with different ports](../recipes/ports.md)).

## How the container runs

| Environment variable | When not set | Contents |
|---|---|---|
| `ID_WWW_USER` | The ID inside the image is kept | The user ID of the user `www` inside the container. When you assign a host directory, pass the ID of its owner |
| `ID_WWW_GROUP` | The ID inside the image is kept | Likewise, the group ID |

## General settings

| Environment variable | When not set | Contents |
|---|---|---|
| `PBX_NAME` | `MikoPBX system` | The name of the PBX. Shown on the login screen |
| `PBX_DESCRIPTION` | Empty | A description of the PBX |
| `PBX_TIMEZONE` | `Europe/Moscow` | The time zone ([Date and time: time zone and clock synchronization](../system/time-settings.md)) |
| `PBX_LANGUAGE` | `en-en` | The language of the system audio |
| `WEB_ADMIN_LANGUAGE` | `en` | The display language of the web interface. Japanese is `ja` |
| `WEB_ADMIN_LOGIN` | `admin` | The login name of the web interface |
| `WEB_ADMIN_PASSWORD` | `admin` | The password of the web interface |
| `PBX_INTERNAL_EXTENSION_LENGTH` | `3` | The upper limit on the number of digits of an extension number |
| `PBX_RECORD_CALLS` | `1` | Record calls on outside lines |
| `PBX_RECORD_CALLS_INNER` | `1` | Record calls between extensions |
| `PBX_RECORD_SAVE_PERIOD` | `360` | The number of days to keep recordings |
| `SEND_METRICS` | `1` | Send information about abnormal termination to the developers |
| `NTP_SERVER` | `0.pool.ntp.org` | The server to synchronize the time with |

**If you write `WEB_ADMIN_PASSWORD` in `compose.yaml`, the password is left in plain text in the file.** Environment variables are written back at every startup, so even if you change the password on the screen, it returns to the value in the file at the next startup. If you use it, limit who can read the file and pass the value from a separate file such as `.env`.

## Ports

| Environment variable | When not set | Contents |
|---|---|---|
| `WEB_PORT` | `80` | Web interface and API (HTTP) |
| `WEB_HTTPS_PORT` | `443` | Web interface and API (HTTPS) |
| `SSH_PORT` | `22` | SSH |
| `SIP_PORT` | `5060` | SIP |
| `TLS_PORT` | `5061` | SIP over TLS |
| `RTP_PORT_FROM` | `10000` | The start of the RTP range |
| `RTP_PORT_TO` | `10800` | The end of the RTP range |
| `IAX_PORT` | `4569` | IAX2 |
| `AMI_PORT` | `5038` | AMI |
| `AJAM_PORT` | `8088` | AJAM and ARI (HTTP) |
| `AJAM_PORT_TLS` | `8089` | AJAM and ARI (HTTPS) |
| `BEANSTALK_PORT` | `4229` | Beanstalkd, used to hand off internal jobs |
| `REDIS_PORT` | `6379` | Redis, used internally |
| `GNATS_PORT` | `4223` | NATS, used internally |

The bottom three are ports used only inside the container. Change them when, with the host-network configuration, their numbers collide with other programs on the host.

## Network

| Environment variable | When not set | Contents |
|---|---|---|
| `ENABLE_USE_NAT` | Disabled | Set it to `1` to run as if behind a NAT router |
| `EXTERNAL_SIP_IP_ADDR` | Empty | The IP address on the outside of the router |
| `EXTERNAL_SIP_HOST_NAME` | Empty | The host name on the outside of the router |
| `EXTERNAL_SIP_PORT` | `5060` | The port on the outside of the router that receives SIP |

Their meaning is explained in [Network interfaces: set addresses and NAT](../network/interfaces.md).

## SSH

| Environment variable | When not set | Contents |
|---|---|---|
| `SSH_LOGIN` | `root` | The SSH login name |
| `SSH_AUTHORIZED_KEYS` | Empty | The public keys allowed to log in |
| `SSH_DISABLE_SSH_PASSWORD` | `1` | Forbids login with a password |

## Other settings

This lists only some of them. The names of the environment variables are the same as the names of the constants in the MikoPBX source file [`PbxSettingsConstantsTrait.php`](https://github.com/mikopbx/Core/blob/2026.9.5/src/Common/Models/PBXSettings/PbxSettingsConstantsTrait.php), and every setting defined there can be passed as an environment variable. These include the mail sending settings (such as `MAIL_SMTP_HOST`) and the codes for operations during a call (such as `PBX_FEATURE_BLIND_TRANSFER`).
