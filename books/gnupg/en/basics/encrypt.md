# `--encrypt` / `--decrypt`: send an encrypted file

Alice wants to send Bob an estimate. She will attach it to an email, so she encrypts it first; then it does not matter who reads it along the way.

Alice already has Bob's public key; she has checked that it belongs to Bob and has signed it. [Key exchange and trust](../exchange/README.md) explains how to receive and check a key.

```console
$ gpg --list-keys
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

Give `--encrypt` (`-e`) the recipient with `--recipient` (`-r`). You can name the recipient by email address. The estimate here is a one-line Japanese sentence that states the amount.

```console
$ printf '見積金額は 120 万円です\n' > estimate.txt
$ gpg --encrypt --recipient bob@example.com estimate.txt
$ ls -l estimate.txt*
-rw-rw-rw- 1 alice alice  33 Dec  4 12:46 estimate.txt
-rw-rw-rw- 1 alice alice 215 Dec  4 12:46 estimate.txt.gpg
```

`estimate.txt.gpg` is the encrypted file, and the original `estimate.txt` stays in place. Alice sends the encrypted file to Bob.

Now Bob decrypts it. To play the part of Bob's machine, switch the GnuPG home directory.

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
見積金額は 120 万円です
```

`--decrypt` (`-d`) writes the decrypted content to standard output. The lines that start with `gpg:` go to standard error and show which key the file was encrypted to. Because this uses Bob's secret key, you are asked for the passphrase here if one is set. To save the result in a file, use `--output` (`-o`).

```console
$ gpg --output estimate-bob.txt --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
$ cat estimate-bob.txt
見積金額は 120 万円です
```

Nobody but Bob can decrypt it. Even Alice cannot decrypt a file she encrypted for Bob.

```console
$ export GNUPGHOME=$HOME/.gnupg
$ gpg --decrypt estimate.txt.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: public key decryption failed: No secret key
gpg: decryption failed: No secret key
```

Alice's secret key cannot open a file that was encrypted for Bob. If you want to read back what you sent, add yourself to `--recipient` as well. [`--encrypt` / `--recipient`: encrypt for chosen recipients](../encrypt/recipients.md) explains how.

To paste the result into a channel that carries only text, such as an email body, add `--armor` (`-a`). The output then uses ASCII characters only.

```console
$ gpg --armor --encrypt --recipient bob@example.com --output estimate.asc estimate.txt
$ head -3 estimate.asc
-----BEGIN PGP MESSAGE-----

hF4DQ1jzckFf7CUSAQdAKBd/72orbwVLXYJ7qIRQLYgualCy2kGuRIR80WTNYn4w
```
