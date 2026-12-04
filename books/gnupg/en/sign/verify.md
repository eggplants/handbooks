# `--verify` and `gpgv`: verify a signature

The result of verifying a signature comes in two forms: messages for people to read, and exit codes and status output for scripts to read. The sample file holds a single Japanese line that reads "Release v1.0".

```console
$ printf 'v1.0 を公開する\n' > release.txt
$ gpg --detach-sign release.txt
$ GNUPGHOME=$HOME/bobhome gpg --verify release.txt.sig release.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

`Good signature from "alice <alice@example.com>" [full]` is the success message. The `using EDDSA key` line shows the fingerprint of the key that was used for the signature.

## When you do not have the public key

Without the signer's public key, you cannot verify.

```console
$ mkdir -m 700 /tmp/empty
$ gpg --homedir /tmp/empty --verify release.txt.sig release.txt; echo "exit code: $?"
gpg: keybox '/tmp/empty/pubring.kbx' created
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Can't check signature: No public key
exit code: 2
```

`Can't check signature: No public key` means that it cannot be determined whether the signature is correct; it does not mean that the signature is fake. Import the public key and verify again.

## Judging the result by exit code

`--verify` returns exit code 0 if the signature is correct. It returns 1 if the signature is not correct, for example because of tampering, and 2 in cases such as when verification is impossible for lack of the public key. In a script, judge by the exit code, not by the wording of the messages. In the example below, the file is changed to a Japanese line that reads "Do not release v1.0" and then restored.

```console
$ gpg --verify release.txt.sig release.txt 2>/dev/null; echo "valid signature: $?"
valid signature: 0
$ printf 'v1.0 を公開しない\n' > release.txt
$ gpg --verify release.txt.sig release.txt 2>/dev/null; echo "tampered: $?"
tampered: 1
$ printf 'v1.0 を公開する\n' > release.txt
$ gpg --homedir /tmp/empty --verify release.txt.sig release.txt 2>/dev/null; echo "no public key: $?"
no public key: 2
```

## `--status-fd`: get the result in machine-readable form

With `--status-fd 1`, the result is printed to standard output as lines that start with `[GNUPG:]`. When another program uses `gpg`, it can read the result without depending on the wording of the output.

```console
$ gpg --status-fd 1 --verify release.txt.sig release.txt 2>/dev/null
[GNUPG:] NEWSIG
[GNUPG:] KEY_CONSIDERED 2FD338D8F81B116C9016F77A24588DEDE66E3739 0
[GNUPG:] SIG_ID YOhkLWRtAPISjgKtwM0AUTx0eQ8 2026-12-04 1796388429
[GNUPG:] GOODSIG 24588DEDE66E3739 alice <alice@example.com>
[GNUPG:] VALIDSIG 2FD338D8F81B116C9016F77A24588DEDE66E3739 2026-12-04 1796388429 0 4 0 22 10 00 2FD338D8F81B116C9016F77A24588DEDE66E3739
[GNUPG:] TRUST_ULTIMATE 0 pgp
```

`GOODSIG` means success and `BADSIG` means failure. The `VALIDSIG` line contains the fingerprint of the signing key and the time of the signature. **A correct signature and a trustworthy signing key are separate matters.** When you see `GOODSIG`, also check the validity of that key on the lines that start with `TRUST_`.

## `gpgv`: verify and nothing else

`gpgv` is a small command that only verifies signatures. It does not use the trust database and regards only the keys in the keyring you give it as correct. It suits cases where you want to verify the signatures on released files with a fixed public key.

```console
$ gpg --export alice@example.com > alice.gpg
$ gpgv --keyring ./alice.gpg release.txt.sig release.txt; echo "exit code: $?"
gpgv: Signature made Fri Dec  4 12:47:09 2026 UTC
gpgv:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpgv: Good signature from "alice <alice@example.com>"
exit code: 0
```

Create the public key file you pass to `--keyring` with `--export`. `gpgv` does not judge whether a key is trustworthy. It is up to you, the one who passes the key, to make sure it is one you have already checked.
