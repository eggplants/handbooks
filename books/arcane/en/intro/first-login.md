# First login and the administrator password

Even if you connect to a freshly started Arcane in a browser, you do not know which user name and password to log in with. On its first start, Arcane creates one administrator and writes the password to a file.

## Get the initial password

The first administrator's user name is `arcane`, and the password is generated at random. It is written to `/app/data/initial-admin-password` in the manager's container, so copy it to the host and read it. The manager's image has no `cat`, so you cannot read it with `docker exec`. Use `docker compose cp` instead.

```console
$ cd ~/arcane
$ docker compose cp arcane:/app/data/initial-admin-password .
 arcane Copying arcane:/app/data/initial-admin-password to .
 arcane Copied arcane:/app/data/initial-admin-password to .
$ cat initial-admin-password
AK273BTZ4AMNBS2TBIYSJLH6DX
```

## Log in and change the password

Open <http://localhost:3552> in a browser to see the login screen. Enter `arcane` and the password.

![The login screen. Enter the user name and password and press "Sign in to Arcane"](../images/screen-login.png)

Right after you log in with the initial password, you cannot go to any other screen, and Arcane asks you to change the password.

![The password change screen that appears right after logging in with the initial password](../images/screen-password-change.png)

By default, the new password must be at least 12 characters and include at least one uppercase letter, one lowercase letter, one digit, and one symbol. A value that does not meet these conditions is rejected. You can change the conditions in "Authentication" under "System".

When the change is done, the dashboard opens. From then on, log in with the new password.

**The initial password file stays in `/app/data` after you change the password.** Arcane does not delete this file itself (confirmed in the source). The manager's image has neither `cat` nor `rm` (passing either to `--entrypoint` failed to start the container), so to delete the file, use another container that mounts the same volume. Deleting it was not tested.

## Choose the first administrator yourself

You can skip fetching the initial password and start with a user name and password you choose. Pass the following two environment variables to the manager.

| Environment variable | Description |
|---|---|
| `ARCANE_DEFAULT_ADMIN_USERNAME` | The first administrator's user name (default: `arcane`) |
| `ARCANE_DEFAULT_ADMIN_PASSWORD` | The first administrator's password. If you do not set it, a random one is generated |

When you set the password, no file is written, and you are not asked to change it at the first login. The password you set is also checked against the rules above, and a value that does not meet them fails with the error `invalid ARCANE_DEFAULT_ADMIN_PASSWORD` (confirmed in the source; not tested). The randomly generated password is not subject to this check.

`ARCANE_DEFAULT_ADMIN_USERNAME` and `ARCANE_DEFAULT_ADMIN_PASSWORD` are used only on the first start, when there are no users yet. Changing the values after the database exists does not change the existing administrator's password. [When you forget the administrator password](../access/recovery.md) covers recovery from a forgotten password.

If you specify `ARCANE_DEFAULT_ADMIN_DISABLED=true`, Arcane does not create the first administrator. Use this when you run Arcane with external login only ([Single sign-on with OIDC](../access/oidc.md)).
