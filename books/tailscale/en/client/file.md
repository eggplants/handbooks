# `tailscale file`: send files

Using cloud storage or a USB stick just to pass a single note to another device is overkill. `tailscale file` sends a file directly to a node in the same tailnet (Taildrop).

## `tailscale file cp`: send

Write the destination as the node name followed by `:`. Send `memo.txt` from `laptop` to `server`.

```console
$ echo "Tomorrow's meeting is at 10 a.m." > memo.txt
$ tailscale file cp memo.txt server:
```

`tailscale file cp --targets` lists the nodes you can send to.

```console
$ tailscale file cp --targets
100.64.0.2	server
```

## `tailscale file get`: receive

A file that has been sent is placed in the inbox that the receiving `tailscaled` keeps. `tailscale file get` moves files from the inbox into a directory of your choice.

```console
$ mkdir -p inbox
$ tailscale file get inbox
$ cat inbox/memo.txt
Tomorrow's meeting is at 10 a.m.
```

With `--wait`, if the inbox is empty it waits until a file arrives. `--loop` keeps receiving files as they arrive. What happens when a file with the same name already exists in the destination is set by `--conflict` (`skip`, `overwrite`, or `rename`). The default is `skip`, which leaves the existing file and the file in the inbox untouched and reports an error.

**Files in the inbox stay in the state directory of `tailscaled` until you move them with `tailscale file get`.** You should check now and then whether files you do not intend to accept are piling up.

Taildrop with headscale needs `taildrop.enabled` to be on in the configuration file (the default).
