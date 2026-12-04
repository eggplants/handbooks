# Hosts other than GitHub

Work repositories often live on GitLab or on your company's GitHub Enterprise Server. ghq can get a repository from any host if you pass its URL. The location is under a directory named after the host.

```console
$ ghq get https://gitlab.com/gitlab-org/cli
     clone https://gitlab.com/gitlab-org/cli -> /home/alice/ghq/gitlab.com/gitlab-org/cli
       git clone --recursive https://gitlab.com/gitlab-org/cli /home/alice/ghq/gitlab.com/gitlab-org/cli
```

For hosts other than github.com, ghq detects the repository's VCS before cloning. The order of detection and the setting that skips it are explained in [VCS detection and `--vcs`](vcs.md).

The host that gets filled in when you omit it is `github.com`. If you mainly use GitLab or a similar host, you can change the host that is filled in with `ghq.defaultHost` ([How the owner and host are filled in](owner.md)).

## Repositories whose name and actual location differ

ghq can also get repositories whose name differs from where the repository actually lives, as with Go modules. The actual repository for `golang.org/x/sync` is at `go.googlesource.com/sync`. As Go does, ghq finds the real repository from the `go-import` meta tag on the page it retrieves with `?go-get=1` appended. The location is `golang.org/x/sync`, exactly the name you passed.

```console
$ ghq get golang.org/x/sync
     clone https://golang.org/x/sync -> /home/alice/ghq/golang.org/x/sync
       git clone --recursive https://go.googlesource.com/sync /home/alice/ghq/golang.org/x/sync
```

## AWS CodeCommit

ghq treats AWS CodeCommit URLs in the `codecommit://` form as Git. If the URL omits the region, ghq looks for the region in this order: the environment variable `AWS_REGION`, the environment variable `AWS_DEFAULT_REGION`, and the output of `aws configure get region`.
