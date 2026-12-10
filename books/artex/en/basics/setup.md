# First-time setup: set the administrator password

A freshly started ARTEX has no password. At that point, anyone who opens `http://127.0.0.1:8787` can set the administrator password. If a stranger sets it first, within the few minutes after you expose the port, that ARTEX belongs to them. The global edition prevents this race with a setup token. When you set the password, it makes you enter a 32-character string that only someone who can read the server log knows.

## Find the setup token

Until a password is set, ARTEX creates a setup token every time it starts and prints it on the `[auth]` lines of the log. The token value is hidden here.

```console
$ docker logs artex 2>&1 | grep -E 'Setup token|enter the value|warning'
2026/12/09 21:03:49 [auth] the admin password has not been set yet. Setup token: XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
2026/12/09 21:03:49 [auth] enter the value above in the "Setup token" field on the first screen (/setup), or send it as setup_token in the POST /api/auth/init body. This token is never sent over the network and is only visible in this console log
2026/12/09 21:03:49 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

The warning on the third line appears when ARTEX listens on `:8787` (all interfaces) inside the container. Whether it can be reached from outside the container depends on how you publish the port, such as `-p 127.0.0.1:8787:8787` in `docker run`.

If you restart ARTEX while the password is still unset, the token changes to a new value. Old lines stay in the log, so use the bottom one. The `grep '설정 토큰'` in the official README matches a Korean log message. It does not match the default English log and prints nothing.

## Set it on the screen

Open `http://127.0.0.1:8787` in a browser, and you are taken to `/setup`.

![The Set up password screen. It has three fields, Setup token, New password, and Confirm password, and a Set password and log in button](../images/screen-setup.png)

Paste the value from the log into "Setup token", enter the same password in "New password" and "Confirm password", and press "Set password and log in". The password must be at least 8 characters and at most 72 bytes. There is no field for the username, which is fixed to `ARTEX`.

If it works, you are logged in and taken to the Tasks screen. If it does not, one of the messages in the following table appears.

| Message shown | Cause |
|---|---|
| Enter the setup token | "Setup token" is empty |
| The password must be at least 8 characters | The password is shorter than 8 characters |
| The two passwords don't match | The passwords in the two fields differ |
| The setup token is incorrect. Enter the setup token printed on the [auth] line of the server console log | The token is wrong. The log shows `initial setup rejected: setup token mismatch` |
| A password has already been set | Someone has already set it |

When the last message appears, someone set the password first. If the log has an `admin password initialised` line, it shows when that happened and from which address.

## Set it without the screen

For setting up servers automatically, there are two environment variables.

`ARTEX_SETUP_TOKEN` fixes the setup token to a value you choose. The log does not print the value. It says "The setup token is the value of environment variable ARTEX_SETUP_TOKEN (not printed to the log)". You can use a string of your own choosing as the value that you enter on the screen or send through the API.

```console
$ docker logs artex7 2>&1 | grep '\[auth\]'
2026/12/09 21:04:43 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 21:04:43 [auth] the admin password has not been set yet. The setup token is the value of environment variable ARTEX_SETUP_TOKEN (not printed to the log)
2026/12/09 21:04:44 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

`ARTEX_ADMIN_PASSWORD` sets the administrator password at startup, without going through `/setup`.

```console
$ docker logs artex6 2>&1 | grep '\[auth\]'
2026/12/09 21:04:43 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 21:04:43 [auth] initialised the admin password from environment variable ARTEX_ADMIN_PASSWORD (username ARTEX)
```

This variable takes effect only while the password is not yet set. Even if you restart with a different value on the same database, the password does not change. A value shorter than 8 characters is ignored, the log says `ignoring ARTEX_ADMIN_PASSWORD because it is shorter than 8 characters; initialise with the setup token instead`, and ARTEX falls back to the setup token method. The value of an environment variable can be read with `docker inspect`, so once the password is set, you can remove the variable.

## How login works

After you set the password, enter the username `ARTEX` and the password on the login screen. The login screen also has the checkbox for agreeing to the Usage Notice, which is covered in [Permitted use](../intro/authorized-use.md).

When login succeeds, ARTEX issues a token (JWT), and the browser stores it in `localStorage` under `artex_token` and also writes the same value to a cookie of the same name for 7 days (the cookie is set from JavaScript, so it is not HttpOnly). The token is valid for 7 days, and when it expires you return to the login screen. The signing key is stored in `jwt.key`, in the same place as the executable. In the container that is `/app/jwt.key`, which is outside the `data/` volume.

- If you restart the container with `docker restart`, the key stays and tokens keep working.
- If you re-create the container (`docker rm` and then `docker run`), the key is regenerated and tokens already issued stop working. The password remains in PostgreSQL, so you do not need to set it again. Just log in again.

After five failed logins in a row, the sixth attempt returns `429` and a cooldown begins. The cooldown starts at 30 seconds, doubles with each further failure, and tops out at 10 minutes. During the cooldown, even the correct password gets `429`. ARTEX counts per source address and does not trust `X-Forwarded-For`. Behind a reverse proxy, all connections appear to come from the same address, so keep that in mind. [Restricting access: bind address and CORS](../ops/network.md) has the details.

To change the password, or if you forget it, see [When you forget the password](../ops/password.md).
