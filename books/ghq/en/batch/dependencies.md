# Getting the repositories of your dependencies

When you read a project, you also start wanting to read the source of the libraries it depends on, on your own machine. The list of dependencies is written inside the project, so if you extract it and pass it to `ghq get`, you can gather all the dependencies under the root at once.

## Go modules

For a Go project, print the paths of the dependency modules with `go list -m` and pass them to `ghq get`.

```console
$ cd ~/ghq/github.com/x-motemen/ghq
$ go list -m -f '{{if not .Main}}{{.Path}}{{end}}' all | ghq get -P --shallow
```

`go list -m all` prints the main module (the project you are in) and all the modules it depends on. The `-f` template excludes the main module and prints only the paths. If you only want to read them, add `--shallow` to speed up getting them.

If direct dependencies are enough, leave out the indirect ones too.

```console
$ go list -m -f '{{if not (or .Main .Indirect)}}{{.Path}}{{end}}' all
github.com/Songmu/gitconfig
github.com/mattn/go-isatty
github.com/motemen/go-colorine
github.com/otiai10/copy
github.com/saracen/walker
github.com/urfave/cli/v3
golang.org/x/net
golang.org/x/sync
golang.org/x/text
```

A Go module path does not always match the repository's URL. ghq handles the following two cases.

For a module whose actual repository is on a different host, such as `golang.org/x/sync`, ghq finds the actual repository from the `go-import` meta tag ([Hosts other than GitHub](../get/hosts.md)). The clone source is `go.googlesource.com/sync`, but the location is `golang.org/x/sync`, the same as the module path.

Some modules, such as `github.com/urfave/cli/v3`, have a major version at the end of the path. A repository on github.com is determined by the two levels `<owner>/<repo>`, so ghq clones `github.com/urfave/cli`.

```console
$ ghq get github.com/urfave/cli/v3
     clone https://github.com/urfave/cli/v3 -> /home/alice/ghq/github.com/urfave/cli/v3
       git clone --recursive https://github.com/urfave/cli /home/alice/ghq/github.com/urfave/cli
```

The first `clone` line shows the source and location built directly from the argument. ghq then determines the actual repository, so the source and location on the `git clone` line are `github.com/urfave/cli` without `/v3`, and the clone ends up at `~/ghq/github.com/urfave/cli`.

## Git submodules

`ghq get` clones submodules inside the parent repository. If you also take part in developing a submodule, it is easier to work with a separate, independent clone under the root, apart from the one inside the parent.

The URLs of submodules are written in `.gitmodules`. In the top-level directory of the parent repository, read the URLs with `git config` and pass them to `ghq get`.

```console
$ cd ~/ghq/github.com/alice/app
$ git config --file .gitmodules --get-regexp '\.url$'
submodule.vendor/foo.url https://github.com/example/foo.git
submodule.third_party/bar.url git@github.com:example/bar.git
$ git config --file .gitmodules --get-regexp '\.url$' | awk '{ print $2 }' | ghq get -P
```

`git config --file .gitmodules --get-regexp '\.url$'` prints pairs of `submodule.<name>.url` and the URL, one pair per line. `awk` extracts only the URL in the second column and passes it to `ghq get`.

`.gitmodules` sometimes contains a URL relative to the parent repository, such as `../foo.git`. Git interprets this URL starting from the parent's remote URL.

ghq resolves an argument that starts with `../` from the directory you are in and reads the resulting position under the root as a URL ([Getting a sibling repository by relative path](../get/relative.md)). If you got the parent repository with ghq, the parent's directory is at the location that matches its remote URL. So if you run the command in the parent's top-level directory, the relative URL points to the same repository as it does for Git.

```console
$ cd ~/ghq/github.com/alice/app
$ git config --file .gitmodules --get-regexp '\.url$'
submodule.lib.url ../lib.git
$ git config --file .gitmodules --get-regexp '\.url$' | awk '{ print $2 }' | ghq get -P
  resolved relative "../lib.git" to "https://github.com/alice/lib.git"
     clone https://github.com/alice/lib.git -> /home/alice/ghq/github.com/alice/lib
/home/alice/ghq/github.com/alice/lib
```

Git interprets `../lib.git` from the parent's remote (`https://github.com/alice/app`) and gets `https://github.com/alice/lib.git`; ghq interprets it from the parent's directory (`~/ghq/github.com/alice/app`) and arrives at the same URL.
