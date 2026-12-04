# Main commands and options

This page groups the commands and options used in this book by purpose. The right-hand column links to the page with the fuller explanation. For the complete list, see `man gpg` or the `gpg` chapter of the GnuPG documentation.

## Creating and managing keys

| Command | Description | Details |
|---|---|---|
| `--quick-gen-key`, `--quick-generate-key` | Creates a key from a user ID, algorithm, usage and expiration date | [`--quick-gen-key`: create a key with a chosen algorithm and expiration date](../keys/generate.md) |
| `--full-gen-key`, `--full-generate-key` | Creates a key interactively | Same as above |
| `--quick-add-key` | Adds a subkey | [`--quick-add-key`: add a subkey](../keys/subkey.md) |
| `--quick-set-expire` | Changes the expiration date | [`--quick-set-expire`: extend the expiration date](../keys/expire.md) |
| `--quick-add-uid`, `--quick-revoke-uid` | Adds or revokes a user ID | [`--quick-add-uid` / `--quick-revoke-uid`: add and remove user IDs](../keys/uid.md) |
| `--gen-revoke` | Creates a revocation certificate | [`--gen-revoke`: create a revocation certificate](../keys/revoke.md) |
| `--list-keys`, `-k` | Lists public keys | [`--list-keys` / `--list-secret-keys`: list keys](../keys/list.md) |
| `--list-secret-keys`, `-K` | Lists secret keys | Same as above |
| `--list-sigs` | Lists keys together with their signatures | Same as above |
| `--fingerprint` | Shows fingerprints | [Checking a key by its fingerprint](../exchange/fingerprint.md) |
| `--delete-keys` | Deletes a public key from the keyring | [`--quick-sign-key`: sign someone's key](../exchange/sign-key.md) |

## Sharing and trusting keys

| Command | Description | Details |
|---|---|---|
| `--export` | Outputs a public key | [`--export` / `--import`: share a public key](../exchange/export-import.md) |
| `--export-secret-keys` | Outputs a secret key | Same as above |
| `--export-secret-subkeys` | Outputs only the secret subkeys | [Back up your keys and move them to another machine](../recipes/migrate.md) |
| `--import` | Imports a key | [`--export` / `--import`: share a public key](../exchange/export-import.md) |
| `--show-keys` | Lists the keys in a file without importing them | Same as above |
| `--quick-sign-key`, `--quick-lsign-key` | Signs someone's key, or adds a local signature | [`--quick-sign-key`: sign someone's key](../exchange/sign-key.md) |
| `--edit-key` | Edits a key interactively (such as `trust`) | [How trust works](../exchange/trust.md) |
| `--export-ownertrust`, `--import-ownertrust` | Exports or imports owner trust | Same as above |
| `--check-trustdb` | Recalculates the trust database | Same as above |
| `--send-keys`, `--recv-keys`, `--search-keys`, `--refresh-keys` | Exchanges keys with a keyserver | [Keyservers and Web Key Directory](../exchange/network.md) |
| `--locate-keys` | Looks for a key by email address | Same as above |

## Encryption, signing and verification

| Command or option | Description | Details |
|---|---|---|
| `--encrypt`, `-e` | Encrypts | [`--encrypt` / `--recipient`: encrypt for chosen recipients](../encrypt/recipients.md) |
| `--recipient`, `-r` | Specifies a recipient | Same as above |
| `--encrypt-to` | Specifies a key that is always added as a recipient | Same as above |
| `--hidden-recipient`, `-R` | Hides the key ID of the recipient | Same as above |
| `--symmetric`, `-c` | Encrypts with a passphrase alone | [`--symmetric`: encrypt with a passphrase alone](../encrypt/symmetric.md) |
| `--decrypt`, `-d` | Decrypts, and verifies the signature too if there is one | [`--decrypt`: read the output of decryption](../encrypt/decrypt.md) |
| `--sign`, `-s` | Embeds the signature in the data | [`--sign` / `--clearsign` / `--detach-sign`: choose a signature format](../sign/sign.md) |
| `--clearsign` | Signs while keeping the text readable | Same as above |
| `--detach-sign`, `-b` | Puts the signature in a separate file | Same as above |
| `--local-user`, `-u` | Chooses the key to sign with | Same as above |
| `--verify` | Verifies a signature | [`--verify` and `gpgv`: verify a signature](../sign/verify.md) |
| `--status-fd` | Outputs the result in machine-readable form | Same as above |
| `--armor`, `-a` | Makes the output text format | [`--encrypt` / `--decrypt`: send an encrypted file](../basics/encrypt.md) |
| `--output`, `-o` | Specifies the output file | Same as above |
| `--list-packets` | Shows the packets of encrypted or signed data | [`--decrypt`: read the output of decryption](../encrypt/decrypt.md) |

## Controlling execution

| Option | Description | Details |
|---|---|---|
| `--batch` | Asks no questions and fails where it would have asked | [`--gen-revoke`: create a revocation certificate](../keys/revoke.md) |
| `--yes` | Answers "yes" to all confirmation questions | [`--encrypt` / `--recipient`: encrypt for chosen recipients](../encrypt/recipients.md) |
| `--pinentry-mode loopback` | Passes the passphrase to `gpg` without using pinentry | [`pinentry-program`: choose the passphrase prompt](../agent/pinentry.md) |
| `--passphrase`, `--passphrase-file`, `--passphrase-fd` | Pass the passphrase | Same as above |
| `--homedir` | Specifies the home directory | [`GNUPGHOME`: switch keyrings](../config/gnupghome.md) |
| `--trust-model always` | Skips the validity check of keys | [How trust works](../exchange/trust.md) |
| `--faked-system-time` | Runs with a false clock | [`--quick-set-expire`: extend the expiration date](../keys/expire.md) |
