# Summary

- [Introduction](README.md)

## Part 1: Getting ready

- [The idea behind `ghq`](concept.md)
- [Installation](install.md)
- [Quick tour](tour/README.md)
  - [`ghq get`: clone a repository from a URL](tour/get.md)
  - [`ghq list`: pick a repository and move into it](tour/list.md)

## Part 2: Getting repositories

- [How `ghq get` turns an argument into a location](get/README.md)
  - [How the owner and host are filled in](get/owner.md)
  - [Getting a sibling repository by relative path](get/relative.md)
  - [SSH and authentication](get/ssh.md)
  - [Hosts other than GitHub](get/hosts.md)
  - [VCS detection and `--vcs`](get/vcs.md)
  - [Limiting the branches and history you clone](get/narrow.md)
  - [`-u` / `--update`: update repositories you have already cloned](get/update.md)
  - [`-l` / `--look`: open a shell in a repository after getting it](get/look.md)
- [Getting many repositories through a pipe](batch/README.md)
  - [Setting up the same repositories on another machine](batch/new-machine.md)
  - [Getting repositories from `gh` lists](batch/github.md)
  - [Getting the repositories of your dependencies](batch/dependencies.md)

## Part 3: Listing repositories

- [The output of `ghq list`](list/README.md)
  - [Picking a repository with `fzf` and moving into it](list/fzf.md)
  - [Narrowing down with a search term](list/query.md)
  - [`-e` / `--exact`: print only repositories whose names match exactly](list/exact.md)
  - [`--unique`: print the shortest unique names](list/unique.md)
  - [`--vcs`: list repositories by VCS](list/vcs.md)

## Part 4: Managing where repositories live

- [Changing and adding roots](root/README.md)
  - [`ghq.&lt;url&gt;.root`: use separate roots for work and personal repositories](root/url-root.md)
- [`--bare` / `--clean-bare`: arrange worktrees side by side](worktree.md)
- [`ghq migrate`: move clones in from outside the root](migrate.md)
- [`ghq create`: create a new repository under the root](create.md)
- [`ghq rm`: remove clones you no longer need](rm.md)

## Appendix

- [Settings and environment variables](appendix/config.md)
