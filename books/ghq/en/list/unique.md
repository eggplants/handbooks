# `--unique`: print the shortest unique names

With `--unique`, ghq prints each repository with the shortest name that distinguishes it from the others.

```console
$ ghq list
github.com/Songmu/ghq-handbook
github.com/Songmu/gitconfig
github.com/alice/dotfiles
github.com/alice/hello
github.com/junegunn/fzf
github.com/peco/peco
github.com/someone/dotfiles
github.com/x-motemen/ghq
gitlab.com/alice/dotfiles
$ ghq list --unique
fzf
ghq
ghq-handbook
gitconfig
github.com/alice/dotfiles
gitlab.com/alice/dotfiles
hello
peco
someone/dotfiles
```

ghq starts with the repository name, extends it to `<owner>/<repo>` and then to `<host>/<owner>/<repo>`, and uses the first form that no longer overlaps with another repository. There are three `dotfiles`, so ghq extends the name to `<owner>/<repo>`. Of those, `alice/dotfiles` exists on both github.com and gitlab.com, so ghq extends it to include the host.

Short names suit completion candidates and on-screen display. With `ghq list` and the `-e` option, you can turn the name you choose back into an absolute path.

```console
$ cd "$(ghq list -p -e "$(ghq list --unique | fzf)")"
```

With `--unique`, `-p` is ignored. When the same repository exists in several roots, ghq counts only the copy in the primary root.
