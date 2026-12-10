# When you forget the password

ARTEX has only one account. The user name is fixed to `ARTEX`, and the login screen has no link for forgotten passwords. There is no mechanism to reissue one by email either. If you lose the password, you end up rewriting the hash in the database yourself. The repository has a script for that.

```console
$ ./reset-password.sh -m docker -c pg --exec docker -U artex -d artex8 -p 'lab-password-4' -y
· 배포 모드: docker
· 대상: 컨테이너 pg 안 psql -U artex -d artex8(exec=docker)
✓ ARTEX 관리자 비밀번호를 재설정했습니다. 사용자 이름 ARTEX + 새 비밀번호로 로그인하세요(서비스를 재시작할 필요가 없습니다).
  기존에 발급된 로그인 세션(토큰)은 몇 초 안에 모두 무효화됩니다. 계정이 선점·유출된 뒤의 복구라면 커스텀 도구·MCP·LLM·알림 설정도 함께 점검하세요.
```

The database name `artex8` belongs to a separate database that was made for this experiment. The output is in Korean. It means "deployment mode: docker", "target: `psql` inside container `pg`", "reset ARTEX's administrator password; log in with the user name `ARTEX` and the new password (no service restart needed)", and "all login sessions (tokens) issued so far will be invalidated within a few seconds; if this is a recovery after the account was taken over or leaked, also check the custom tools, MCP, LLM, and notification settings".

## If you remember the current password

If you remember the current password, use "Change password" in the ARTEX user's menu at the bottom of the sidebar. In the dialog, you enter the current password and then the new password twice. The API is `POST /api/auth/change-password`, and the body has `old_password` and `new_password`. The new password must be at least 8 characters and at most 72 bytes (bcrypt's limit).

```console
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"nope-nope","new_password":"lab-password-3"}'
{"error":"The current password is incorrect"}
 [401]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"lab-password-2","new_password":"short"}'
{"error":"The password must be at least 8 characters"}
 [400]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"lab-password-2","new_password":"lab-password-3"}'
{"ok":true,"token":"<new token>"}
 [200]
```

If the current password is wrong, it counts as a failure and brings you closer to the login limit ([Restricting access: bind address and CORS](network.md)). On success, the response contains a new token for the person who made this operation.

The dialog's description says that tokens already issued stay valid until they expire, even after the password is changed. In fact, it is the opposite. The token's signing key is made by combining `jwt.key` with the password's hash. When the password changes, the key changes, so every token issued before the change becomes unusable. A token taken just before the change returned `401` on the first call after the change.

```console
$ curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks
401
```

The README's "First-run protection" section also says that changing the password ends all sessions.

## If you forgot it

When you forget the password, use the repository's `reset-password.sh`. The script is not in the release zip. `git clone` the repository, or fetch the files at the release's tag.

When you run it, it asks for the new password twice (you can also pass it with `-p`, but then the password appears in the process list and the shell history), confirms, and writes it to the database. The hash is made not by ARTEX but by PostgreSQL's `pgcrypto` extension inside the database. The format is bcrypt, compatible with ARTEX's login verification. The password is passed with an environment variable and `psql`'s `\getenv`, and does not appear in the process's arguments.

| What you choose | Option |
|---|---|
| The database is a Docker container | `-m docker`. It runs `psql` inside the container. Pass the container name with `-c`, `compose` (`docker compose exec`) or `docker` (`docker exec`) with `--exec`, and the user and database with `-U` and `-d`. If omitted, it reads `POSTGRES_*` from `.env` |
| The database is reachable from the host | `-m local`. It uses the host's `psql`. The connection is read from `--dsn`, or `ARTEX_PG_DSN`, or the `database` in `config.json` |
| Skip the confirmation | `-y` |
| Specify neither | The script decides: `local` if there is a connection setting, `ARTEX_PG_DSN`, or `config.json`, and `docker` if there is a `docker-compose.yml` and `docker` is usable |

This book's verification environment was a container named `pg`, so the script was run with `-m docker`, as in the example above. No service restart was needed after running it. A token issued before the change kept working for a few seconds, and after that became unusable. That time is the 2 seconds of the cache that loads the password hash.

```console
$ for i in $(seq 0 14); do c=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks); printf "t+${i}s=$c "; [ "$c" = 401 ] && break; sleep 1; done; echo
t+0s=200 t+1s=200 t+2s=401
```

Login with the original password failed, and login with the new password succeeded.

```console
$ curl -s -X POST -H 'Content-Type: application/json' http://127.0.0.1:8787/api/auth/login \
    -d '{"username":"ARTEX","password":"lab-password-3"}'
{"error":"Incorrect username or password"}
$ curl -s -X POST -H 'Content-Type: application/json' http://127.0.0.1:8787/api/auth/login \
    -d '{"username":"ARTEX","password":"lab-password-4"}' | jq -c '{ok: (.token != null)}'
{"ok":true}
```

The procedure of running with `-m local` from the host was not tried in this book.

### When you cannot use the script

If the script is not at hand, do the same rewrite with SQL. It is the same statement that the script runs. So that the password does not remain in a command-line argument, write the SQL in a file and pass it from standard input.

```console
$ cat reset.sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;
INSERT INTO settings(key, value)
VALUES ('auth.password_hash', crypt('lab-password-5', gen_salt('bf', 10)))
ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = now();
$ docker exec -i pg psql -U artex -d artex8 -v ON_ERROR_STOP=1 < reset.sql
NOTICE:  extension "pgcrypto" already exists, skipping
CREATE EXTENSION
INSERT 0 1
$ rm reset.sql
```

In the verification environment, with this SQL too, login worked with the new password and the previous password no longer passed. The file contains the password in plain text, so delete it right after running it. After that, if you change the password again to a new value with "Change password" on the screen, the value written in the file is no longer used.

## If you suspect a takeover

If you suspect not that you forgot the password but that someone learned it, check the settings after you rewrite it. ARTEX has several openings that let a logged-in person run code.

| What to look at | Why |
|---|---|
| Custom tools (including those that `auto` made with `create_custom_tool`) | `command` and `script` tools run inside ARTEX's container. In the trial run, the user was `root` ([Skills, MCP, and Tools: add tools](../extend/skills-mcp-tools.md)) |
| MCP servers | A `stdio` MCP server runs its command as it is inside ARTEX's server |
| Notification channels | Whether findings flow to a destination you do not know ([Notifications: tell the outside world about results](../extend/notify.md)) |
| LLM profiles | Whether `base_url` points to a relay you do not know. The contents of conversations go out there ([LLM profiles: a connection per model](../llm/profiles.md)) |
| The global proxy and the web search proxy | Whether the exit of traffic has been rewritten ([System settings: global defaults](../system/settings.md)) |
| Intercept rules and Asset blocking | Whether the interception and exclusion rules have been loosened ([Intercept rules: stop a tool run and check it](../safety/intercept-rules.md)) |
| Workspace | Whether files you do not know have been placed. Whether `traffic/_ca/mitmproxy-ca.pem` has been taken out ([Workspace: work with the working files](../system/workspace.md)) |

If you think credentials have leaked, also recreate, at their issuers, the LLM API keys and the secrets you put into MCP and notifications. A key that is in the database in plain text cannot be protected by changing the password, if it has already been read.

## What to know

- The account is only one, with the user name `ARTEX`. The password must be at least 8 characters and at most 72 bytes.
- When you change the password, every token issued before the change becomes invalid. The dialog's description says the opposite.
- If you forget the password, rewrite the hash in the database with `reset-password.sh`. No restart is needed. An old token keeps passing for only a few seconds.
- The script is not in the release zip. The same rewrite can be done with SQL.
- If you suspect a takeover, check the custom tools, MCP, notifications, LLM, proxies, and rules.
