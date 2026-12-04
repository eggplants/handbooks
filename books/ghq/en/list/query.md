# Narrowing down with a search term

If you pass one argument to `ghq list`, it prints only the repositories that contain that string. The part that is compared is `<owner>/<repo>`, without the host.

```console
$ ghq list ghq
github.com/Songmu/ghq-handbook
github.com/x-motemen/ghq
```

Because the comparison leaves out the host, `ghq list github` does not select the repositories on github.com. It lists the repositories whose owner name or repository name contains `github`.

Combined with `-p`, it gives the absolute path of the repository it finds.

```console
$ ghq list -p fzf
/home/alice/ghq/github.com/junegunn/fzf
```

## Uppercase and lowercase

If the search term is all lowercase, ghq compares without regard to case. If it contains even one uppercase letter, ghq distinguishes case. This is the same idea as Vim's `smartcase`.

```console
$ ghq list songmu
github.com/Songmu/ghq-handbook
github.com/Songmu/gitconfig
$ ghq list Songmu
github.com/Songmu/ghq-handbook
github.com/Songmu/gitconfig
```

`ghq list SONGMU` prints nothing.

## Narrowing down by host

If the first part of the search term, split at `/`, looks like a host name (letters follow a `.`, as in `gitlab.com`), ghq first narrows the list to the repositories on that host and then compares the rest.

```console
$ ghq list gitlab.com/dot
gitlab.com/alice/dotfiles
```

To narrow down by host alone, add a `/` at the end. Without the `/`, ghq searches for the string `gitlab.com` in the owner and repository names.

```console
$ ghq list gitlab.com/
gitlab.com/alice/dotfiles
```

## Searching by URL

If you pass a URL as the search term, ghq converts it to the form it takes under the root and then searches. It works with a URL copied from the browser's address bar and with a Git remote URL.

```console
$ ghq list https://github.com/x-motemen/ghq
github.com/x-motemen/ghq
$ ghq list git@github.com:x-motemen/ghq.git
github.com/x-motemen/ghq
```

ghq accepts only one search term. The second and later ones are ignored.
