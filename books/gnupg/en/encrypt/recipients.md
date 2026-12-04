# `--encrypt` / `--recipient`: encrypt for chosen recipients

If you send a file to Bob alone, one recipient is enough. But sometimes you want to send the same material to a fixed group of people, or to be able to read back what you sent yourself. You add recipients by repeating `--recipient`.

```console
$ printf 'Plans for next month\n' > plan.txt
$ gpg --encrypt --recipient bob@example.com --recipient alice@example.com --output plan.gpg plan.txt
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg --list-packets plan.gpg 2>/dev/null | grep 'pubkey enc'
:pubkey enc packet: version 3, algo 18, keyid 4358F372415FEC25
:pubkey enc packet: version 3, algo 18, keyid 902AFD0826DB49E3
```

The encrypted file now contains one `pubkey enc packet` for each recipient. It can be decrypted with either Alice's or Bob's secret key.

```console
$ gpg --decrypt plan.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
Plans for next month
$ GNUPGHOME=$HOME/bobhome gpg --decrypt plan.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
Plans for next month
```

## Omitting a recipient

Listing yourself as a recipient every time is tedious, so if you write `encrypt-to` in the configuration file `~/.gnupg/gpg.conf`, that key is always added as a recipient. On the command line, use `--encrypt-to`.

```console
$ gpg --encrypt --encrypt-to alice@example.com --recipient bob@example.com --output plan2.gpg plan.txt
$ gpg --decrypt plan2.gpg
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
Plans for next month
```

If you leave out `--recipient`, `gpg` asks for the recipient interactively. In a script, always pass it with `--recipient`.

## Hiding the recipient

An encrypted file contains key IDs that show which keys it was encrypted to. If you want to hide the recipient, use `--hidden-recipient` (`-R`).

```console
$ gpg --encrypt --hidden-recipient bob@example.com --output plan3.gpg plan.txt
$ gpg --list-packets plan3.gpg 2>/dev/null | grep 'pubkey enc'
:pubkey enc packet: version 3, algo 18, keyid 0000000000000000
$ GNUPGHOME=$HOME/bobhome gpg --decrypt plan3.gpg
gpg: encrypted with ECDH key, ID 0000000000000000
gpg: anonymous recipient; trying secret key 4358F372415FEC25 ...
gpg: okay, we are the anonymous recipient.
Plans for next month
```

The key ID field is `0000000000000000`. The receiving `gpg` tries the secret keys it holds one after another to decrypt the file.

## When the output file already exists

If the file named with `--output` already exists, `gpg` asks whether to overwrite it. With `--batch` it cannot ask, so it fails.

```console
$ gpg --batch --encrypt --recipient bob@example.com --output plan.gpg plan.txt
gpg: plan.txt: encryption failed: File exists
$ gpg --batch --yes --encrypt --recipient bob@example.com --output plan.gpg plan.txt
```

When it is fine to overwrite, add `--yes`.
