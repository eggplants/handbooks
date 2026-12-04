# How the owner and host are filled in

You can pass `ghq get` just a repository name, as in `ghq get dotfiles`. ghq then fills in the owner, but the name it fills in is not necessarily your GitHub username.

```console
$ ghq get dotfiles
     clone https://github.com/alice/dotfiles -> /home/alice/ghq/github.com/alice/dotfiles
```

If you have configured nothing, this `alice` is your login name (the environment variable `USER`). If your GitHub username differs from your login name, ghq either tries to clone a repository that does not exist and fails, or clones someone else's repository with the same name.

## The order for filling in the owner

ghq checks the following in order and uses the first value it finds as the owner.

![ghq checks ghq.completeUser, ghq.user, the GitHub username, and USER in that order, and uses the first value it finds](../images/owner-flow.svg)

1. If the Git setting `ghq.completeUser` is `false`, the repository name is also used as the owner (`peco` becomes `peco/peco`).
2. The value of the Git setting `ghq.user`.
3. The value set as your GitHub username. ghq looks at values such as the environment variable `GITHUB_USER` and the Git setting `github.user`.
4. The environment variable `USER` (`USERNAME` on Windows).

Step 3 looks at the following values, in this order. If you remember setting one of them and still end up with an unintended owner, check them in this order.

1. The environment variable `GITHUB_USER`
2. The username in the configuration file of the hub command (`~/.config/hub`)
3. The Git setting `credential.username` (the one that applies to `https://github.com`)
4. The Git setting `github.user`
5. The username found by searching the GitHub API with the email address in the Git setting `user.email`
6. The Git setting `user.username`

## If you often get your own repositories, use `ghq.user`

If you write your GitHub username in `ghq.user`, your login name no longer matters. If your GitHub username is `alice-dev`, set it like this.

```console
$ git config --global ghq.user alice-dev
$ ghq get dotfiles
     clone https://github.com/alice-dev/dotfiles -> /home/alice/ghq/github.com/alice-dev/dotfiles
```

## If you often get repositories named after their owner, use `ghq.completeUser`

Many repositories have the same owner name and repository name, such as `peco/peco`, `vim/vim`, and `ruby/ruby`. If you often get such repositories, set `ghq.completeUser` to `false`. ghq then uses the repository name as the owner too.

```console
$ git config --global ghq.completeUser false
$ ghq get peco
     clone https://github.com/peco/peco -> /home/alice/ghq/github.com/peco/peco
```

This setting applies only to `ghq get`. `ghq create` and `ghq rm` fill in the owner with steps 2 through 4, in that order, regardless of `ghq.completeUser`.

## When you omit the host

If you omit the host, ghq fills in `github.com`. If you mainly use GitHub Enterprise Server or GitLab, you can change the host that is filled in with `ghq.defaultHost`.

```console
$ git config --global ghq.defaultHost gitlab.com
$ ghq get alice/dotfiles
     clone https://gitlab.com/alice/dotfiles -> /home/alice/ghq/gitlab.com/alice/dotfiles
```

However, step 3 of filling in the owner looks for a github.com username even if you change `ghq.defaultHost`. If you pass only a repository name for a host other than github.com, setting `ghq.user` is the safer choice.
