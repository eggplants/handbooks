# Files and environment variables

## Files in the home directory

These are the files created in the home directory (`~/.gnupg` by default) and their roles. You can check the actual location with `gpgconf --list-dirs homedir`.

| File | Role |
|---|---|
| `gpg.conf` | Configuration of `gpg`. [`gpg.conf`: set default options](../config/gpg-conf.md) |
| `gpg-agent.conf` | Configuration of `gpg-agent`. [How long a passphrase is remembered](../agent/cache.md) |
| `dirmngr.conf` | Configuration of `dirmngr`, such as the keyserver to use. [Keyservers and Web Key Directory](../exchange/network.md) |
| `common.conf` | Settings shared by several programs, such as `use-keyboxd` |
| `public-keys.d/` | The database where `keyboxd` stores public keys |
| `pubring.kbx` | The keyring of public keys when `keyboxd` is not used |
| `private-keys-v1.d/` | The directory where `gpg-agent` stores secret keys. Each key becomes a file named after its keygrip |
| `trustdb.gpg` | The trust database. It stores owner trust |
| `openpgp-revocs.d/` | Revocation certificates created automatically when a key is created. [`--gen-revoke`: create a revocation certificate](../keys/revoke.md) |
| `sshcontrol` | The list of keygrips of keys that are treated as SSH keys. Deprecated and replaced by the `Use-for-ssh` attribute. [`enable-ssh-support`: use `gpg-agent` as the SSH agent](../ssh/gpg-agent-ssh.md) |
| `S.gpg-agent` and the other `S.*` files | Sockets used to communicate with the daemons |

## Environment variables

| Variable | Description |
|---|---|
| `GNUPGHOME` | The home directory. [`GNUPGHOME`: switch keyrings](../config/gnupghome.md) |
| `GPG_TTY` | The terminal where passphrases are asked. Set it to the value of `$(tty)`. [`pinentry-program`: choose the passphrase prompt](../agent/pinentry.md) |
| `SSH_AUTH_SOCK` | The socket that `ssh` asks to sign. It points to the SSH socket of `gpg-agent`. [`enable-ssh-support`: use `gpg-agent` as the SSH agent](../ssh/gpg-agent-ssh.md) |

## Main settings of `gpg-agent.conf`

| Setting | Default | Description |
|---|---|---|
| `default-cache-ttl` | 600 | How long the passphrase is remembered, in seconds. It is extended each time it is used |
| `max-cache-ttl` | 7200 | The maximum time the passphrase is remembered, in seconds |
| `default-cache-ttl-ssh` | 1800 | `default-cache-ttl` for SSH keys |
| `max-cache-ttl-ssh` | 7200 | `max-cache-ttl` for SSH keys |
| `pinentry-program` | `pinentry` | The program for the passphrase prompt |
| `enable-ssh-support` | None | Makes `gpg-agent` act as an SSH agent |
