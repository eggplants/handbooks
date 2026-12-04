# Requirements

GnuPG is distributed as source code and mainly targets Unix-like operating systems such as Linux. On macOS you can use the Homebrew package. The steps for building a Windows installer are described in `doc/HACKING` in the source tree.

To build from source you need the following libraries. `configure` reports any that are missing.

| Library | Required version | Purpose |
|---|---|---|
| libgpg-error | 1.56 or later | Error codes and shared components |
| libgcrypt | 1.12.0 or later | Cryptographic algorithms |
| libassuan | 3.0.0 or later | Communication between `gpg` and the daemons |
| libksba | 1.6.3 or later | X.509 and CMS handling |
| npth | 1.2 or later | Threads for the daemons |
| SQLite | 3.27 or later | Key database of `keyboxd` |

You also need Pinentry, which asks for passphrases. Pinentry is a separate package from GnuPG itself. You do not need it to build GnuPG, but most operations that use a secret key call it at run time.

Distribution packages are sometimes older than the 2.5 series. For example, the `gnupg` package in Debian 13 (trixie) is version 2.4.7. Command output differs slightly between versions, so if it does not match the output in this book, check your version with `gpg --version`.
