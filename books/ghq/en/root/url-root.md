# `ghq.<url>.root`: use separate roots for work and personal repositories

You may want to keep your work repositories and personal repositories in separate directories. If you set `ghq.<url>.root`, you can change the root for each URL.

For example, suppose you want only the repositories under `github.com/acme` to go in `~/work` (`acme` is an organization name chosen for the example).

```console
$ git config --global 'ghq.https://github.com/acme/.root' '~/work'
```

`~/.gitconfig` then contains the following.

```ini
[ghq "https://github.com/acme/"]
	root = ~/work
```

Repositories of `acme` are cloned under `~/work`, and all others under the existing root.

```console
$ ghq get acme/api
     clone https://github.com/acme/api -> /home/alice/work/github.com/acme/api
$ ghq get x-motemen/ghq
     clone https://github.com/x-motemen/ghq -> /home/alice/ghq/github.com/x-motemen/ghq
```

Only the base directory changes; below it, the same `<host>/<owner>/<repo>` follows as usual, as in `github.com/acme/api`. `~/work` is also added to the output of `ghq root --all`.

```console
$ ghq root --all
/home/alice/ghq
/home/alice/work
```

## How URLs are matched

The URL in the setting and the repository's URL are compared by the rules of Git's `git config --get-urlmatch`. A setting applies if the scheme and host are the same and the path of the setting's URL matches the beginning of the repository URL's path, one `/`-separated segment at a time.

HTTPS and SSH URLs are compared separately. If you want repositories cloned over SSH, with `-p` or with an SCP-style URL, to go in the same root, also add a setting that matches the SSH URL after ghq's conversion (`ssh://git@github.com/acme/...`).

```ini
[ghq "https://github.com/acme/"]
	root = ~/work
[ghq "ssh://git@github.com/acme/"]
	root = ~/work
```

## Repositories that are already cloned

Repositories you cloned before setting a per-URL root are not moved. This is because `ghq get` searches all the roots for the same repository before it decides the location, and uses what it finds as it is. To move one to the new root, move it by hand, or remove it with `ghq rm` and run `ghq get` again.

Also, if you have set the environment variable `GHQ_ROOT`, per-URL roots are not used.

## Separating Git settings for the work directory

If you keep the roots separate, Git's `includeIf` lets you apply a separate configuration only to the repositories under that directory. For example, you can use your work email address for commits in the work repositories only.

```ini
[includeIf "gitdir:~/work/"]
	path = ~/.gitconfig-work
```

If you write your work `user.email` in `~/.gitconfig-work`, that value is used only in repositories under `~/work`.
