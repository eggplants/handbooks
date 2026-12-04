# `pinentry-program`: choose the passphrase prompt

To show the prompt that asks for a passphrase, `gpg-agent` starts a separate program, `pinentry`. The prompt may be text in the terminal or a window on the desktop. Which one is used is decided by `pinentry-program` in `gpg-agent.conf`.

```text
# ~/.gnupg/gpg-agent.conf
pinentry-program /usr/bin/pinentry-curses
```

If you write nothing for `pinentry-program`, `gpg-agent` uses the `pinentry` at the location fixed by the configuration used when GnuPG was built. The `pinentry` line of `gpgconf --list-components` shows that location.

```console
$ gpgconf --list-components | grep pinentry
pinentry:Passphrase Entry:/usr/local/bin/pinentry
$ ls /usr/bin/pinentry* /usr/local/bin/pinentry 2>&1
ls: cannot access '/usr/local/bin/pinentry': No such file or directory
/usr/bin/pinentry
/usr/bin/pinentry-curses
```

In the environment where this book's examples were produced, GnuPG was built with `--prefix=/usr/local`, so `gpg-agent` looks for `/usr/local/bin/pinentry`. The pinentry installed from a package is in `/usr/bin`, so it is not found as it is. If you run an operation that needs a passphrase without it being found, you get the error `No pinentry`.

```console
$ echo hello > hello.txt
$ gpg --pinentry-mode ask --sign hello.txt
gpg: signing failed: No pinentry
gpg: signing failed: No pinentry
```

In this case, give the absolute path of the installed pinentry with `pinentry-program`. A GnuPG installed from a distribution package points to the location of the pinentry that the package installs, so you normally do not need to set it. The package name of pinentry differs by environment: for example `pinentry-gtk2` or `pinentry-qt` for the desktop, `pinentry-curses` for terminal-only use, and `pinentry-mac` for Homebrew on macOS.

## Set `GPG_TTY` when you use a terminal pinentry

A pinentry that appears in the terminal, such as `pinentry-curses`, learns which terminal to use from `GPG_TTY`. Write the following two lines in your shell's initialization file.

```sh
# Put these lines in ~/.bashrc or ~/.zshrc
GPG_TTY=$(tty)
export GPG_TTY
```

If `GPG_TTY` does not match the actual terminal, `pinentry` cannot display the passphrase prompt on the right terminal.

## `--pinentry-mode loopback`: pass the passphrase without a prompt

When you use `gpg` from a script or CI, nobody can type into a prompt. With `--pinentry-mode loopback`, `gpg-agent` does not start pinentry and instead has `gpg` ask for the passphrase directly. You pass the passphrase with one of `--passphrase`, `--passphrase-file` or `--passphrase-fd`.

```console
$ echo 'secret' > pass.txt
$ chmod 600 pass.txt
$ gpg --batch --pinentry-mode loopback --passphrase-file pass.txt --sign hello.txt
$ ls hello.txt.gpg
hello.txt.gpg
```

**A file containing the passphrase is, in effect, the passphrase that protects the key.** Set its permissions to `600`, and do not put it under version control or in a shared directory.
