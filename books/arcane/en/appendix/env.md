# Environment variable reference

This is a list of the environment variables that the manager and the agent read. It was written out from the definitions in the source (`backend/internal/config/config.go`). The default is the value used when nothing is specified.

## Rules for reading them

- For some items, a variable with `_FILE` added to the name (such as `ARCANE_ENCRYPTION_KEY_FILE`) reads the value from a file. This is convenient when you use Docker secrets. For the items that can be read from a file, the text says they can be read through the name with `_FILE` added. `ARCANE_TLS_CERT_FILE` is a variable that passes the path of a certificate, which is a different thing from the mechanism where `_FILE` reads a value from a file.
- Old names that do not start with `ARCANE_` (such as `PROJECTS_DIRECTORY` and `ANALYTICS_DISABLED`) are not read in v3. However, widely used names such as `PUID`, `PGID`, `DOCKER_CONFIG`, `HTTP_PROXY`, and `TZ` are still read. The manager finds old names at startup, shows the name that replaces each one, and stops. `ANALYTICS_DISABLED` and `UPDATE_CHECK_DISABLED` are replaced by names with the opposite sense (`ARCANE_ANALYTICS_ENABLED` and `ARCANE_UPDATE_CHECK_ENABLED`). A variable that has served its purpose, such as `JWT_SECRET`, does not stop startup, and only a warning is shown.

```console
$ docker run --rm --name legacy-test -e ARCANE_ENCRYPTION_KEY=abcdefghijklmnopqrstuvwxyz0123456789abcd -e ANALYTICS_DISABLED=true -e JWT_SECRET=x ghcr.io/getarcaneapp/manager:v3.2.1 2>&1 | sed -E 's/^[0-9\/]+ [0-9:]+ //' | head -n 3
WARN Retired environment variable is set and no longer used; remove it from your environment env=JWT_SECRET
ERROR Failed to run Arcane error="legacy environment variables are no longer read:\nreplace ANALYTICS_DISABLED=true with ARCANE_ANALYTICS_ENABLED=false"
```

## Fix a setting with an environment variable

Many of the settings you can change in Settings on screen can also be decided with an environment variable. The name is the setting's key converted to uppercase `SNAKE_CASE` with `ARCANE_` added. `projectsDirectory` becomes `ARCANE_PROJECTS_DIRECTORY`, and `analyticsEnabled` becomes `ARCANE_ANALYTICS_ENABLED`.

A setting decided by an environment variable can no longer be changed from the screen or the API. If you try to change it, you are refused with `<key> is set by environment variable <name> and cannot be changed` (confirmed in the source). If you specify `ARCANE_UI_CONFIGURATION_DISABLED=true`, all settings become read-only.

## Manager

- `ARCANE_APP_URL` (default: empty. When empty, it is treated as `http://localhost:` followed by the port number): the manager's URL as seen from outside (the proxy's URL, if it is behind a proxy). It is embedded in the agent's enrollment token ([Manage other hosts](../agents/README.md)). When Arcane builds the OIDC redirect URI, it uses this value only when the URI cannot be decided from the request headers ([Single sign-on with OIDC](../access/oidc.md))
- `ARCANE_PORT` (default: `3552`): the port that receives the screen, the API, and agent connections
- `ARCANE_LISTEN` (default: empty): the address to listen on. When empty, it listens on all IP addresses. If you specify a loopback IP such as `127.0.0.1` and `ARCANE_TRUSTED_PROXIES` is empty, `X-Forwarded-*` from a loopback proxy is trusted
- `ARCANE_TRUSTED_PROXIES` (default: empty): the CIDRs of the proxies whose `X-Forwarded-For` is trusted, separated by commas. When empty, the source IP is used directly (except when `ARCANE_LISTEN` is a loopback)
- `ARCANE_TLS_ENABLED` (default: `false`): the manager itself receives HTTPS. It needs both `ARCANE_TLS_CERT_FILE` and `ARCANE_TLS_KEY_FILE`
- `ARCANE_TLS_CERT_FILE`, `ARCANE_TLS_KEY_FILE` (default: empty): the paths of the server certificate and the private key
- `ARCANE_ENVIRONMENT` (default: `production`): `production`, `development`, or `test`
- `ARCANE_ENCRYPTION_KEY` (default: empty): the key that encrypts the secret values that are stored. In production, it needs a passphrase of at least 32 characters, or a 32-byte key that starts with `hex:` or `base64:` ([Installing Arcane](../intro/install.md)). It can be read from a file through the name with `_FILE` added.
- `ARCANE_DATABASE_URL` (default: SQLite at `data/arcane.db`): the database URL. You can specify Postgres ([Installing Arcane](../intro/install.md)). It can be read from a file through the name with `_FILE` added.
- `ARCANE_DEFAULT_ADMIN_USERNAME` (default: `arcane`): the first administrator's user name
- `ARCANE_DEFAULT_ADMIN_PASSWORD` (default: empty): the first administrator's password. It takes effect only at the first startup ([First login and the administrator password](../intro/first-login.md)). It can be read from a file through the name with `_FILE` added.
- `ARCANE_DEFAULT_ADMIN_DISABLED` (default: `false`): does not create the first administrator
- `ARCANE_ADMIN_STATIC_API_KEY` (default: empty): a fixed API key tied to the administrator ([Automate with API keys](../access/api-keys.md)). It can be read from a file through the name with `_FILE` added.
- `ARCANE_OIDC_ROLE_MAPPINGS` (default: empty): the correspondence between OIDC claims and roles ([Single sign-on with OIDC](../access/oidc.md)). It can be read from a file through the name with `_FILE` added.
- `ARCANE_JWT_REFRESH_EXPIRY` (default: `168h`): the validity period of the login refresh token
- `ARCANE_ALLOW_CLI_PASSWORD_RESET` (default: `false`): allows resetting the administrator's password with the server's command ([When you forget the administrator password](../access/recovery.md))
- `ARCANE_ALLOW_CLI_MFA_RESET` (default: `false`): allows removing passkey multi-factor authentication with the server's command
- `ARCANE_UI_CONFIGURATION_DISABLED` (default: `false`): forbids changes in Settings
- `ARCANE_LOCAL_DOCKER_ENABLED` (default: `true`): with `false`, the manager does not manage the Docker on its own host. It cannot be used on an agent
- `ARCANE_ALLOW_DOWNGRADE` (default: `false`): allows startup even when the database schema is newer than the manager that is starting. Take a database backup before you use it ([Upgrade Arcane](../ops/upgrade.md))
- `ARCANE_UPGRADE_KEEP_CONTAINER` (default: `false`): keeps the container used for a self-upgrade after it finishes
- `ARCANE_BACKUP_VOLUME_NAME` (default: `arcane-backups`): the name of the backup volume used when `/backups` is not mounted ([Backup destinations and the recovery key](../backups/README.md))
- `ARCANE_GIT_WORK_DIR` (default: `data/git`): the working directory where Git sync pulls repositories
- `ARCANE_LOG_LEVEL` (default: `info`): how detailed the log is
- `ARCANE_LOG_JSON` (default: `false`): writes the log as JSON
- `ARCANE_FILE_PERM`, `ARCANE_DIR_PERM` (default: `0644` and `0755`): the permissions of the files and directories Arcane creates
- `ARCANE_ACTOR_PORT` (default: `3551`): a port used for internal communication. What that communication is was not checked
- `ARCANE_APNS_RELAY_URL` (default: `https://apns.getarcane.app`): the URL of the server that relays Apple push notifications (APNs). It is used only when the setting `apnsEnabled` is enabled. Not tested
- `ARCANE_APNS_KEY_ALGORITHM` (default: `ed25519`): the type of key that signs requests to the relay server. The key is created on first use and stored encrypted
- `ARCANE_IN_CONTAINER` (default: `false`): states explicitly that it runs inside a container
- `PUID`, `PGID` (default: empty. When not specified, it runs as `65532`): the user ID and group ID that the manager runs as. They become the owner of the project files ([Installing Arcane](../intro/install.md))
- `DOCKER_CONFIG` (default: empty): the directory where Docker's configuration is kept
- `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` (default: empty): passed as they are to the vulnerability scanning container (confirmed in the source). Whether they affect the manager's own connections was not checked
- `TZ` (default: `Local`): the time zone

## Agent

- `ARCANE_AGENT` (default: `false`): runs as an agent
- `ARCANE_AGENT_TOKEN` (default: empty): the enrollment token issued by the manager. It can be read from a file through the name with `_FILE` added.
- `ARCANE_AGENT_TRANSPORT` (default: `auto`): the method of connecting to the manager. `auto` prefers gRPC and falls back to websocket if gRPC cannot be used. `grpc` and `websocket` fix it to one of them
- `ARCANE_AGENT_RECONNECT_INTERVAL` (default: `5`): the number of seconds before reconnecting after a disconnection
- `ARCANE_AGENT_MTLS_MODE` (default: `disabled`): how mutual TLS is used. `disabled`, `optional`, or `required`
- `ARCANE_AGENT_MTLS_CA_FILE`, `ARCANE_AGENT_MTLS_CERT_FILE`, `ARCANE_AGENT_MTLS_KEY_FILE` (default: empty): the paths of the mutual TLS CA, client certificate, and private key
- `ARCANE_AGENT_MTLS_SERVER_NAME`, `ARCANE_AGENT_MTLS_ASSETS_DIR` (default: empty): the server name verified with mutual TLS, and the directory where the certificate files are kept
- `ARCANE_MANAGER_API_URL` (default: empty): the manager's URL. It is deprecated, and no longer needed because the enrollment token now carries the URL

The mutual TLS of `ARCANE_AGENT_MTLS_*` was not tested in this book. You can create the certificate files with `arcane-cli generate mtls` ([Operate with the CLI](../cli/README.md)).
