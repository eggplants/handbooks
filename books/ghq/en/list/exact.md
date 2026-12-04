# `-e` / `--exact`: print only repositories whose names match exactly

A partial match brings up `ghq-handbook` too when you meant to look for `ghq`. With `-e` (`--exact`), ghq prints only the repositories that match the search term exactly.

ghq compares the search term with three forms of the repository path, taken from the end of the path. If the term exactly matches any of `<repo>`, `<owner>/<repo>`, or `<host>/<owner>/<repo>`, ghq prints the repository.

```console
$ ghq list -e ghq
github.com/x-motemen/ghq
$ ghq list -e dotfiles
github.com/alice/dotfiles
github.com/someone/dotfiles
gitlab.com/alice/dotfiles
$ ghq list -e alice/dotfiles
github.com/alice/dotfiles
gitlab.com/alice/dotfiles
```

With `-e`, ghq always distinguishes uppercase from lowercase.

Use this when you want the path of a specific repository in a script. If several repositories have the same name, several lines are printed, so narrow it down by writing the owner name or host name as well.

```console
$ cd "$(ghq list -p -e x-motemen/ghq)"
```
