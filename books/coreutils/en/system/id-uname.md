# `id` / `uname` / `nproc` / `who`: user and machine information

Scripts often check who they are running as and which machine they are running on.

```console
$ whoami
alice
$ id
uid=1000(alice) gid=1000(alice) groups=1000(alice)
$ id -u
1000
$ id -un
alice
$ id -G
1000
$ id -Gn
alice
$ groups
alice
$ id root
uid=0(root) gid=0(root) groups=0(root)
$ id nosuchuser; echo $?
id: ‘nosuchuser’: no such user
1
```

`whoami` prints the effective user name. `id` prints the user ID, the group ID, and all the groups the user belongs to. `-u` prints the user ID, `-g` the group ID, and `-G` the IDs of all groups; adding `-n` turns them into names. Checking whether `id -u` is 0 is the standard way to find out whether you are running as `root`.

```console
$ test "$(id -u)" -eq 0 && echo "root" || echo "not root"
not root
```

## `uname`: the OS and the machine

```console
$ uname -s
Linux
$ uname -m
x86_64
$ uname -n
example
$ uname -o
GNU/Linux
```

`-s` prints the kernel name, `-m` the hardware type (the CPU architecture), `-n` the host name, and `-o` the OS name. `-r` prints the kernel version, and `-a` prints everything. `hostname` and `arch` are not part of coreutils in the default build, so using `uname -n` and `uname -m` avoids differences between environments.

## `nproc`: the number of usable CPUs

```console
$ nproc | grep -qE '^[0-9]+$' && echo 'a number'
a number
$ OMP_NUM_THREADS=2 nproc
2
$ nproc --ignore=1 | grep -qE '^[0-9]+$' && echo 'a number'
a number
```

`nproc` prints the number of CPUs available to the current process. It is used for the default degree of parallelism, as in `make -j$(nproc)`. If the environment variable `OMP_NUM_THREADS` is set, the command returns that value. `--all` prints the total number, including CPUs that cannot be used.

## `who` / `users` / `pinky`: logged-in users

```console
$ who
$ users
$ who -q

# users=0
```

`who` prints the users who are logged in. `users` lists only their names, and `who -q` also prints the count. This container has no login sessions, so the output of `who` and `users` is empty.

## In uutils

The examples listed here produce the same output in uutils as in GNU.

```console
$ id
uid=1000(alice) gid=1000(alice) groups=1000(alice)
$ id -Gn
alice
$ uname -s
Linux
$ uname -n
example
$ who
$ logname; echo $?
root
0
$ OMP_NUM_THREADS=2 nproc
2
$ OMP_NUM_THREADS=2 nproc
2
```
