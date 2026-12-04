# Encrypt a directory for backup

When you put a backup on external storage or in the cloud, you want the files to be unreadable to other people. If you bundle the directory with `tar` and pipe it to `gpg`, you get an encrypted backup in a single file. The two sample files in the example each hold a one-line Japanese note, one meaning "Network configuration" and the other "Password list".

```console
$ mkdir -p project/docs
$ echo 'ネットワーク構成' > project/docs/network.txt
$ echo 'パスワード一覧' > project/credentials.txt
$ tar czf - project | gpg --encrypt --recipient alice --output project.tar.gz.gpg
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ ls -l project.tar.gz.gpg
-rw-rw-rw- 1 alice alice 418 Dec  4 12:47 project.tar.gz.gpg
```

`tar czf -` writes the archive to standard output. `gpg` reads from standard input and writes the encrypted data to the file named by `--output`. The plaintext archive is never written to disk.

To restore, connect the commands in the opposite direction.

```console
$ mkdir restore
$ gpg --decrypt project.tar.gz.gpg 2>/dev/null | tar xzf - -C restore
$ find restore -type f
restore/project/docs/network.txt
restore/project/credentials.txt
```

## `gpgtar`: use the command bundled with GnuPG

GnuPG ships with `gpgtar`, which can stand in for `tar`. You can write the encryption options in a single command.

```console
$ gpgtar --encrypt --recipient alice --output project.gpg project
$ rm -rf restore2; mkdir restore2
$ gpgtar --decrypt --directory restore2 project.gpg 2>&1 | tail -2
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
$ find restore2 -type f
restore2/project/docs/network.txt
restore2/project/credentials.txt
```

**Even for a backup meant for yourself, do not forget to put yourself in `--recipient`.** A key that was not made a recipient cannot decrypt. If you want to encrypt with a passphrase alone, you can also use `gpgtar --symmetric`.
