# Configuration files and the home directory

The configuration of `gpg` is kept in the home directory, divided into one configuration file per program. If you know which setting goes in which file, it is easier to find the cause when a setting has no effect.

![The home directory ~/.gnupg, containing gpg.conf, gpg-agent.conf, dirmngr.conf, common.conf, private-keys-v1.d, public-keys.d and trustdb.gpg](../images/homedir.svg)

The default home directory is `~/.gnupg`, and you can change it with `GNUPGHOME`. Each configuration file is named after the program it belongs to, such as `gpg.conf`, `gpg-agent.conf` and `dirmngr.conf`. Settings shared by several programs go in `common.conf`. In a configuration file, you write one option per line: a long option of `gpg` without the leading `--`.
