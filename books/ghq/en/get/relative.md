# Getting a sibling repository by relative path

When you are working under the root, you can also pass `ghq get` a relative path that starts with `./` or `../`. ghq resolves the relative path to an absolute path from the directory you are in, and reads its position relative to the root as a URL.

```console
$ cd ~/ghq/github.com/Songmu
$ ghq get ./gitconfig
  resolved relative "./gitconfig" to "https://github.com/Songmu/gitconfig"
     clone https://github.com/Songmu/gitconfig -> /home/alice/ghq/github.com/Songmu/gitconfig
       git clone --recursive https://github.com/Songmu/gitconfig /home/alice/ghq/github.com/Songmu/gitconfig
Cloning into '/home/alice/ghq/github.com/Songmu/gitconfig'...
Got the repo to the following:
/home/alice/ghq/github.com/Songmu/gitconfig
```

Use this when you are reading one repository and want another one from the same owner. From inside a repository, `../` can point to a sibling repository.

```console
$ cd ~/ghq/github.com/x-motemen/ghq
$ ghq get ../gore
  resolved relative "../gore" to "https://github.com/x-motemen/gore"
```

The resulting URL is HTTPS. With `-p`, ghq converts it to an SSH URL before cloning.

A relative path can be read as a URL only when it points to a location under the root. If you pass `./foo` from outside the root, ghq cannot interpret it as a URL and fails with an error.

```console
$ cd ~/old
$ ghq get ./foo
     error failed to get "./foo": invalid repository path in URL "https://github.com/./foo": dot path components are not allowed
```
