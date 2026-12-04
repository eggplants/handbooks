# SSH and authentication

When you pass a shorthand, `ghq get` converts it to an HTTPS URL and clones from that. There are separate ways to clone over SSH and to get a private repository that requires authentication.

## Using SSH with `-p`

With `-p`, ghq converts the URL to the form `ssh://git@<host>/<path>` and clones from that.

```console
$ ghq get -p x-motemen/ghq
     clone ssh://git@github.com/x-motemen/ghq -> /home/alice/ghq/github.com/x-motemen/ghq
       git clone --recursive ssh://git@github.com/x-motemen/ghq /home/alice/ghq/github.com/x-motemen/ghq
```

ghq also clones over SSH when you pass an SCP-style URL (`git@github.com:x-motemen/ghq.git`). In both cases, the location under the root is `github.com/x-motemen/ghq`, the same as with HTTPS.

## Switching to SSH with a Git setting

If adding `-p` every time is a nuisance, use Git's `url.<base>.insteadOf`. If you put the following setting in `~/.gitconfig`, Git rewrites URLs that begin with `https://github.com/` to `git@github.com:`.

```ini
[url "git@github.com:"]
	insteadOf = https://github.com/
```

ghq still passes the HTTPS URL to `git clone`, and Git rewrites it to SSH when it connects. This rewriting applies to every Git operation, not only those that ghq runs. On a machine where you have not registered an SSH key, even cloning public repositories will fail.

If you want to keep getting repositories over HTTPS and use SSH only for pushes, use `pushInsteadOf`.

```ini
[url "git@github.com:"]
	pushInsteadOf = https://github.com/
```

## Getting a private repository over HTTPS

To clone a private repository over HTTPS, you must set things up so that Git can use your credentials. For GitHub, log in with the GitHub CLI (`gh`) and run `gh auth setup-git`; Git then uses the credentials that `gh` holds.

```console
$ gh auth login
$ gh auth setup-git
$ ghq get alice/private-repo
```

ghq itself does not handle authentication; it leaves everything to `git`. If `git clone` can clone the repository, `ghq get` can too.
