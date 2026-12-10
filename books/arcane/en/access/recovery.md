# When you forget the administrator password

You forgot the administrator's password, and there is no other administrator. Arcane's screen has no "forgot your password" link. How do you get back in when you cannot log in? If you run a command inside the manager's container, you can set the administrator's password again.

## Allow the reset

This command is disabled by default. You can use it only after you pass the environment variable `ARCANE_ALLOW_CLI_PASSWORD_RESET=true` to Arcane's container and start it again.

```console
$ docker exec arcane /app/arcane admin reset-password --username arcane
Error: CLI password reset is disabled; set ARCANE_ALLOW_CLI_PASSWORD_RESET=true to enable it
```

It is refused with "CLI password reset is disabled". If you leave it enabled all the time, anyone who can get into the container can change the administrator's password. Add the environment variable only when you need it, and remove it when you are done.

## `admin reset-password`: reset the password

After you add the environment variable and restart Arcane, run it again. The command takes the new password interactively from the terminal. You cannot pass it as an argument. Add `-it` to `docker exec` to connect a terminal.

```console
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:50 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:50 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Error: password must be at least 12 characters and include an uppercase letter, a lowercase letter, a number, and a symbol
```

If the password does not meet the requirements, it stops here. The requirements are the ones set in "General" under "Authentication" in System (by default, at least 12 characters, including an uppercase letter, a lowercase letter, a digit, and a symbol). If it meets them, the reset succeeds.

```console
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:51 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:51 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Password reset successfully for global administrator "arcane"
```

Only a user who has the Admin role assigned for the whole manager (a global administrator) can be reset. When a user name that does not exist was passed, it was refused with `global administrator "nobody" not found`. When a user whose role is Viewer was passed, it was refused with `does not have effective global administrator permissions`. Both are refused after the password is entered.

You can log in right away with the reset password.

## The delay before logged-in sessions end

When you reset the password, all of that user's logged-in sessions become invalid. They do not end immediately, though. Arcane remembers a verified token for 60 seconds (confirmed in the source), and during that time it accepts the same cookie even after the reset. Once that time has passed, it returns 401. If you reset the password because you suspect a leak, wait about 70 seconds after the reset. The next example shows the result of calling `/api/auth/me` with the same cookie before the reset, right after it, and after waiting 70 seconds.

```console
$ curl -s -c old.jar -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | jq -c '{success}'
{"success":true}
$ curl -s -b old.jar -o /dev/null -w 'Before the reset: %{http_code}\n' localhost:3552/api/auth/me
Before the reset: 200
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:52 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:52 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Password reset successfully for global administrator "arcane"
$ curl -s -b old.jar -o /dev/null -w 'Right after the reset: %{http_code}\n' localhost:3552/api/auth/me
Right after the reset: 200
$ curl -s -b old.jar -o /dev/null -w 'After 70 seconds: %{http_code}\n' localhost:3552/api/auth/me
After 70 seconds: 401
```

## `admin reset-mfa`: remove multi-factor authentication

When a user who set up multi-factor authentication with a passkey loses the passkey, remove it with `docker exec -it arcane /app/arcane admin reset-mfa --username <user name>`. The environment variable `ARCANE_ALLOW_CLI_MFA_RESET=true` is required. When you run it, it disables the passkey multi-factor authentication and the recovery codes and revokes all of that user's sessions. Before it runs, you are asked to type `RESET`. This command was not tested.

## Remove the environment variable when you are done

Remove the environment variable and start Arcane again.
