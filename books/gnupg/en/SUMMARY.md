# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Before you start](intro/README.md)
  - [What GnuPG is](intro/what-is-gnupg.md)
  - [Requirements](intro/requirements.md)
  - [Installing GnuPG](intro/install.md)
- [Basic usage](basics/README.md)
  - [`--quick-gen-key`: create your own key](basics/key.md)
  - [`--encrypt` / `--decrypt`: send an encrypted file](basics/encrypt.md)
  - [`--detach-sign` / `--verify`: sign a file and detect tampering](basics/sign.md)

## Part 2: Using GnuPG

- [Managing keys](keys/README.md)
  - [`--quick-gen-key`: create a key with a chosen algorithm and expiration date](keys/generate.md)
  - [`--list-keys` / `--list-secret-keys`: list keys](keys/list.md)
  - [`--quick-add-key`: add a subkey](keys/subkey.md)
  - [`--quick-set-expire`: extend the expiration date](keys/expire.md)
  - [`--quick-add-uid` / `--quick-revoke-uid`: add and remove user IDs](keys/uid.md)
  - [`--gen-revoke`: create a revocation certificate](keys/revoke.md)
- [Key exchange and trust](exchange/README.md)
  - [`--export` / `--import`: share a public key](exchange/export-import.md)
  - [Checking a key by its fingerprint](exchange/fingerprint.md)
  - [`--quick-sign-key`: sign someone's key](exchange/sign-key.md)
  - [How trust works](exchange/trust.md)
  - [Keyservers and Web Key Directory](exchange/network.md)
- [Encryption and decryption](encrypt/README.md)
  - [`--encrypt` / `--recipient`: encrypt for chosen recipients](encrypt/recipients.md)
  - [`--symmetric`: encrypt with a passphrase alone](encrypt/symmetric.md)
  - [`--decrypt`: read the output of decryption](encrypt/decrypt.md)
- [Signing and verification](sign/README.md)
  - [`--sign` / `--clearsign` / `--detach-sign`: choose a signature format](sign/sign.md)
  - [`--verify` and `gpgv`: verify a signature](sign/verify.md)
- [`gpg-agent` and pinentry](agent/README.md)
  - [How long a passphrase is remembered](agent/cache.md)
  - [`pinentry-program`: choose the passphrase prompt](agent/pinentry.md)
  - [`gpgconf` and `gpg-connect-agent`: control the daemons](agent/gpgconf.md)
- [Configuration files and the home directory](config/README.md)
  - [`gpg.conf`: set default options](config/gpg-conf.md)
  - [`GNUPGHOME`: switch keyrings](config/gnupghome.md)
- [SSH and smartcards](ssh/README.md)
  - [`enable-ssh-support`: use `gpg-agent` as the SSH agent](ssh/gpg-agent-ssh.md)
  - [Keeping a key on a smartcard](ssh/smartcard.md)

## Part 3: Recipes

- [Recipes](recipes/README.md)
  - [Sign Git commits](recipes/git.md)
  - [Encrypt a directory for backup](recipes/backup.md)
  - [Verify the signature of a download](recipes/verify-download.md)
  - [Back up your keys and move them to another machine](recipes/migrate.md)

## Appendix

- [Main commands and options](appendix/options.md)
- [Files and environment variables](appendix/files.md)
