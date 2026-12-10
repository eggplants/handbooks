# Operations

Moving ARTEX from one person's test use to a place that several people use adds four things to watch: who can connect, where the data is, how to raise the version, and what to do when the password is lost.

1. [Restricting access: bind address and CORS](network.md): who gets to see port 8787 and port 8788. Notes for placing ARTEX behind a reverse proxy are here too.
2. [Data and backups](backup.md): what the four things, PostgreSQL, `data/`, `skills/`, and the signing key, are kept for, and how to keep them.
3. [Updating: self-update and rollback](update.md): the difference between the screen's "Update now" and `update.sh`, and why the screen's update does not work in the global edition.
4. [When you forget the password](password.md): recreate the administrator's password with `reset-password.sh`.

None of these is an explanation of a feature. They are about what to set and what to check. For the actual screens and operations, go back to [System](../system/README.md).
