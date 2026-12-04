# `GNUPGHOME`: switch keyrings

Sometimes you want to use a different keyring: to experiment without touching your usual keys, to keep separate signing keys for each project, or to create a throwaway keyring in CI. You can switch the home directory with the environment variable `GNUPGHOME` or with `--homedir`.

```console
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ GNUPGHOME=$HOME/bobhome gpg -k
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [ultimate] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [  full  ] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

The same `gpg -k` showed different keys depending on the home directory. Each home directory has its own keyring and configuration files, and runs its own `gpg-agent` and other daemons.

`--homedir` is an option that can be used only on the command line, and it takes precedence over `GNUPGHOME`.

```console
$ gpg --homedir $HOME/bobhome -k
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [ultimate] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [  full  ] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

## Creating a throwaway keyring

To create a throwaway keyring, for example for tests, prepare an empty directory with permissions `700`.

```console
$ mkdir -m 700 /tmp/scratch
$ GNUPGHOME=/tmp/scratch gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'test <test@example.com>'
gpg: keybox '/tmp/scratch/pubring.kbx' created
gpg: /tmp/scratch/trustdb.gpg: trustdb created
gpg: directory '/tmp/scratch/openpgp-revocs.d' created
gpg: revocation certificate stored as '/tmp/scratch/openpgp-revocs.d/7C632EB5FE3EB1E5309331DFF9D70BFA19852C2D.rev'
$ GNUPGHOME=/tmp/scratch gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
/tmp/scratch/pubring.kbx
------------------------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      7C632EB5FE3EB1E5309331DFF9D70BFA19852C2D
uid           [ultimate] test <test@example.com>
sub   cv25519 2026-12-04 [E]
      A3245C176E029542D45F357679C1626C5B01834D
```

When you are done, stop the daemons with `gpgconf` and then delete the directory.

```console
$ GNUPGHOME=/tmp/scratch gpgconf --kill all
```

The first line of the last listing shows where the keys are stored. In the examples so far, `[keyboxd]` appeared there, which means that `keyboxd` holds the public keys. In the throwaway directory, `/tmp/scratch/pubring.kbx` appeared. **Where the public keys are stored depends on how the home directory was created.** If you run `gpg` for the first time when the home directory does not exist yet, `gpg` writes `use-keyboxd` in `common.conf` and starts using `keyboxd`. In a directory you created beforehand with `mkdir -m 700`, the traditional `pubring.kbx` is used. A `~/.gnupg` that you have kept using since an older version also stays with `pubring.kbx`.
