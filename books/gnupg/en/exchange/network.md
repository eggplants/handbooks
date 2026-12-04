# Keyservers and Web Key Directory

Sometimes the other person is far away, and passing around public key files by email, each checked against its fingerprint, is a nuisance. There are two kinds of places where public keys are kept, and `gpg` can fetch keys from either. The examples in this book were run without trying any operation that reaches the network, so this page shows only the form of each command and what it means.

## Keyservers

A keyserver is a public repository that holds public keys and lets anyone search for and fetch them. **`gpg` has no default keyserver.** To use one, you have to configure the server. Write the URL of the server in the configuration file of `dirmngr`, `~/.gnupg/dirmngr.conf`.

```text
# ~/.gnupg/dirmngr.conf
keyserver hkps://keys.openpgp.org
```

After you change the configuration, make `dirmngr` reread it with `gpgconf --reload dirmngr`. You can also skip the configuration and name the server for each command with `--keyserver`.

```console
$ gpg --keyserver hkps://keys.openpgp.org --send-keys 2FD338D8F81B116C9016F77A24588DEDE66E3739
$ gpg --keyserver hkps://keys.openpgp.org --recv-keys 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
$ gpg --keyserver hkps://keys.openpgp.org --search-keys bob@example.com
$ gpg --keyserver hkps://keys.openpgp.org --refresh-keys
```

`--send-keys` sends your public key to the server, and `--recv-keys` fetches the key with the fingerprint you give. `--search-keys` searches by criteria such as an email address. `--refresh-keys` imports updates to the keys in your keyring again, such as extended expiration dates and revocation certificates.

**Fetching a key only imports it; it does not mean that you have checked it.** Anyone can upload a key to a keyserver, so a different key claiming the same email address can exist. After fetching a key, compare its fingerprint through another channel before you use it.

## Web Key Directory

Web Key Directory (WKD) is a scheme in which the web server run by the domain of an email address holds the public keys of the people in that domain. The key for `bob@example.com` is at a URL managed by `example.com`. The email address alone determines where the key lives, so no search is needed.

`--locate-keys` looks for a key by email address and imports it. The search order is set by `--auto-key-locate`, and the default is `local,wkd`: it looks in the keyring first, and queries WKD if the key is not there. **If the key for an email address you named as a recipient is not in your keyring, `gpg` queries WKD automatically, even if you have not configured anything.** In an environment without network access, the query fails and the encryption ends with an error.

```console
$ gpg --auto-key-locate clear,wkd --locate-keys bob@example.com
```

`clear,wkd` means that the default search methods are cleared and only WKD is used. To stop the queries to WKD, write `no-auto-key-locate` in `gpg.conf`.

A domain administrator who sets up WKD can use `gpg-wks-client` and `gpg-wks-server`. WKD rests on the trust that the domain administrator has accepted the user's key, and it does not mean that you have compared the fingerprint of the key yourself.
