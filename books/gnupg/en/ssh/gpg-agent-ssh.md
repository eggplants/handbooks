# `enable-ssh-support`: use `gpg-agent` as the SSH agent

Every time you log in to a server over SSH, you type the passphrase of `~/.ssh/id_ed25519`. You want to bring this key under the management of the same `gpg-agent` that manages your `gpg` keys.

SSH authentication uses an authentication subkey (`[A]`). First, add an authentication subkey to Alice's key.

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 auth 1y
$ gpg -k alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
sub   ed25519 2026-12-04 [A] [expires: 2027-12-04]
      3F02D007681147B343BF812C98F2A4F0AC10D1E3
```

Next, write `enable-ssh-support` in `gpg-agent.conf` and restart `gpg-agent`. This setting is read only at startup, so stop the agent once instead of using `--reload`.

```console
$ echo enable-ssh-support >> ~/.gnupg/gpg-agent.conf
$ gpgconf --kill gpg-agent
$ gpgconf --launch gpg-agent
```

Point the socket that `ssh` uses at the SSH socket of `gpg-agent`.

```console
$ export SSH_AUTH_SOCK=$(gpgconf --list-dirs agent-ssh-socket)
$ echo $SSH_AUTH_SOCK
/home/alice/.gnupg/S.gpg-agent.ssh
$ ssh-add -L; echo "exit code: $?"
The agent has no identities.
exit code: 1
```

No keys are visible yet. **`gpg-agent` treats only keys with the attribute `Use-for-ssh` as SSH keys.** You set the attribute with the `keyattr` command of `gpg-connect-agent`, specifying the keygrip of the key. You can find the keygrip of the authentication subkey with `--with-keygrip`.

```console
$ gpg -k --with-keygrip alice | tail -3
      3F02D007681147B343BF812C98F2A4F0AC10D1E3
      Keygrip = AF6BFF17A08A2289C80FCC9C7C9BBF03D9AA5614
$ KEYGRIP=$(gpg -k --with-keygrip --with-colons alice | awk -F: '/^(sub|ssb)/ { a = ($12 ~ /a/) } a && /^grp/ { print $10; exit }')
$ gpg-connect-agent "keyattr $KEYGRIP Use-for-ssh: true" /bye
OK
$ ssh-add -L
ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAICNznOwhbQATqLd6UsS7mvq8KP9vgczPVLYcftwDmxgy (none)
```

In `keyattr`, write the attribute name with the colon included, as `Use-for-ssh:`. `ssh-add -L` now shows an SSH public key. If you add this line to `~/.ssh/authorized_keys` on the server you log in to, `ssh` authenticates with this key, after having `gpg-agent` ask for the passphrase.

```console
$ ssh-add -l
256 SHA256:vP4r0+80fiFGvjUZhTme+fbSFNsWc8dCn4cfjzpgKtI (none) (ED25519)
```

`ssh-add -l` prints the fingerprint of the key. `(none)` shows that the key has no comment.

In the old method, you wrote the keygrips of keys in a file named `~/.gnupg/sshcontrol`, one per line. This method still works, but `sshcontrol` is deprecated, and replacing it with the `Use-for-ssh` attribute is recommended.

## Putting it in your shell configuration

To point `SSH_AUTH_SOCK` at `gpg-agent` in newly opened shells too, write the settings in your initialization file.

```sh
# Put these lines in ~/.bashrc or ~/.zshrc
export SSH_AUTH_SOCK=$(gpgconf --list-dirs agent-ssh-socket)
gpg-connect-agent updatestartuptty /bye > /dev/null
```

`updatestartuptty` is a command that updates the terminal where the passphrase is asked to the current terminal. When you switch between several terminals, it keeps the passphrase prompt from appearing in a different terminal.
