# SSH and smartcards

SSH secret keys are usually kept as files in `~/.ssh/`, but you would not notice if a file were copied. GnuPG's `gpg-agent` can stand in for an SSH agent, so you can use a GnuPG key for SSH authentication. Because `gpg-agent` holds the key itself, passphrases are also managed by the same mechanism as for your `gpg` keys.

![ssh asks gpg-agent to sign through the socket named by SSH_AUTH_SOCK, and gpg-agent signs with the key](../images/ssh-agent.svg)

When it authenticates, `ssh` asks the socket named by the environment variable `SSH_AUTH_SOCK` to sign. If you point this socket at `gpg-agent` instead of the ordinary `ssh-agent`, `ssh` can authenticate with a GnuPG key without any change. When the key is on a smartcard, the signature is made in the same way, going through `scdaemon`.
