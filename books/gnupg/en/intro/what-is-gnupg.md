# What GnuPG is

GnuPG (GNU Privacy Guard) is a command-line tool that encrypts and signs data according to the OpenPGP standard. It is often called simply GPG. Werner Koch started writing it in 1997, and it is now developed mainly by g10 Code GmbH. It is written in C. Official development takes place at [gnupg.org](https://gnupg.org/), and the same content is also hosted at [github.com/gpg/gnupg](https://github.com/gpg/gnupg). The license is GPL-3.0-or-later.

The name refers to more than the `gpg` command. GnuPG is a small system of cooperating programs, which you can list with `gpgconf --list-components`.

```console
$ gpgconf --list-components
gpg:OpenPGP:/usr/local/bin/gpg
gpgsm:S/MIME:/usr/local/bin/gpgsm
keyboxd:Public Keys:/usr/local/libexec/keyboxd
gpg-agent:Private Keys:/usr/local/bin/gpg-agent
scdaemon:Smartcards:/usr/local/libexec/scdaemon
dirmngr:Network:/usr/local/bin/dirmngr
pinentry:Passphrase Entry:/usr/local/bin/pinentry
```

![gpg at the center, surrounded by keyboxd (public keys), gpg-agent (secret keys), dirmngr (network), scdaemon (smartcards) and pinentry (passphrase entry)](../images/components.svg)

The command you normally type is `gpg`, but `gpg` itself does not store keys: `keyboxd` keeps the public keys, and `gpg-agent` keeps the secret keys. `dirmngr` handles queries to keyservers and Web Key Directory, and `scdaemon` handles smartcard operations. The prompt that asks for a passphrase comes from yet another program, `pinentry`. `gpg` starts these daemons automatically when they are needed, so you rarely have to think about starting them. [`gpg-agent` and pinentry](../agent/README.md) covers them in detail.

Besides `gpg`, GnuPG includes `gpgsm`, which handles S/MIME (X.509 certificates), and `gpgv`, a small program that only verifies signatures. This book concentrates on `gpg` and OpenPGP, which account for most day-to-day use.
