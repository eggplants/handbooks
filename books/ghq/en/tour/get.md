# `ghq get`: clone a repository from a URL

When you give `ghq get` a repository URL, it clones the repository under the root.

```console
$ ghq get https://github.com/x-motemen/ghq
     clone https://github.com/x-motemen/ghq -> /home/alice/ghq/github.com/x-motemen/ghq
       git clone --recursive https://github.com/x-motemen/ghq /home/alice/ghq/github.com/x-motemen/ghq
Cloning into '/home/alice/ghq/github.com/x-motemen/ghq'...
Got the repo to the following:
/home/alice/ghq/github.com/x-motemen/ghq
```

The `clone` line shows which URL is cloned and where. The `git` line is the command ghq actually ran. `--recursive` is there because ghq clones submodules along with the repository. The last two lines show the location of the repository that ghq got.

## Only the path goes to standard output

Of the output, only the last line (the repository path) goes to standard output. All the other lines go to standard error. If you capture the output with command substitution, you can move into the repository right after getting it.

```console
$ cd "$(ghq get x-motemen/ghq)"
```

To drop the log as well, add `-s` (`--silent`). This removes ghq's log and the output of the VCS command and leaves only the path line, which makes it easy to use from scripts.

```console
$ ghq get -s x-motemen/ghq
/home/alice/ghq/github.com/x-motemen/ghq
```

## Ways to write a URL

You can abbreviate the URL. The following four forms all point to the same repository.

| Form | Example |
|---|---|
| URL | `https://github.com/x-motemen/ghq` |
| SCP-style | `git@github.com:x-motemen/ghq.git` |
| Starting at the host | `github.com/x-motemen/ghq` |
| Starting at the owner | `x-motemen/ghq` |

If you omit the host, ghq fills in `github.com`. If you pass an SCP-style URL, ghq clones over SSH ([SSH and authentication](../get/ssh.md)). A trailing `.git` is not part of the location name, so every form clones to `~/ghq/github.com/x-motemen/ghq`.

You can also omit the owner and pass only the repository name. Which owner gets filled in then is explained in [How the owner and host are filled in](../get/owner.md).

## Repositories that are already cloned

If you pass a repository that is already cloned, ghq does nothing. It only prints an `exists` line.

```console
$ ghq get x-motemen/ghq
    exists /home/alice/ghq/github.com/x-motemen/ghq
Got the repo to the following:
/home/alice/ghq/github.com/x-motemen/ghq
```

To bring it up to date, add `-u` (`--update`). For a Git repository with a tracking branch, ghq runs `git pull --ff-only` and then updates the submodules.

```console
$ ghq get -u x-motemen/ghq
    update /home/alice/ghq/github.com/x-motemen/ghq
       git pull --ff-only --no-recurse-submodules
Already up to date.
       git submodule sync
       git -c fetch.recurseSubmodules=false -c submodule.recurse=false submodule update --init
       git submodule foreach --recursive git submodule sync && git -c fetch.recurseSubmodules=false -c submodule.recurse=false submodule update --init
Got the repo to the following:
/home/alice/ghq/github.com/x-motemen/ghq
```

The details of updating, and how to update all of your local repositories at once, are covered in [`-u` / `--update`: update repositories you have already cloned](../get/update.md).
