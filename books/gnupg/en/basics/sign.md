# `--detach-sign` / `--verify`: sign a file and detect tampering

Alice wants Bob to be able to confirm that the estimate she sent him was not altered on the way. If she adds a signature, verification fails when even a single character of the content changes.

There are several kinds of signatures, and `--detach-sign` (`-b`) is the easiest one to try first. It leaves the file as it is and writes only the signature to a separate file.

```console
$ printf '見積金額は 120 万円です\n' > estimate.txt
$ gpg --detach-sign estimate.txt
$ ls -l estimate.txt*
-rw-rw-rw- 1 alice alice  33 Dec  4 12:46 estimate.txt
-rw-rw-rw- 1 alice alice 147 Dec  4 12:46 estimate.txt.sig
```

`estimate.txt.sig` is the signature. Alice sends Bob both the estimate and the signature, and Bob passes `--verify` the signature file followed by the file it covers.

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --verify estimate.txt.sig estimate.txt
gpg: Signature made Fri Dec  4 12:46:59 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

If `Good signature` appears, the file was signed with Alice's secret key and has not changed since she signed it. The `[full]` at the end is the validity: it shows how far Bob's environment regards this key as belonging to Alice herself.

If the amount in the sentence is rewritten along the way, verification fails.

```console
$ printf '見積金額は 12 万円です\n' > estimate.txt
$ gpg --verify estimate.txt.sig estimate.txt; echo "exit code: $?"
gpg: Signature made Fri Dec  4 12:46:59 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: BAD signature from "alice <alice@example.com>" [full]
exit code: 1
```

You get `BAD signature` and exit code 1. In a script, judge success or failure by the exit code, not by the wording of the output.

There are also `--sign`, which embeds the signature in the data, and `--clearsign`, which adds a signature to text that stays readable. [`--sign` / `--clearsign` / `--detach-sign`: choose a signature format](../sign/sign.md) explains the differences.
