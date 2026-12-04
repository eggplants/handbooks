# Installing Tailscale

There are two things to install: `tailscaled`, which runs in the background, and the `tailscale` command, which controls it. Most packages install both together.

## Official packages and the install script

For Linux, Tailscale Inc. distributes packages for each distribution at <https://pkgs.tailscale.com>. There is also a script that adds the repository and installs the package in one step.

```console
$ curl -fsSL https://tailscale.com/install.sh | sh
```

You should read the script before you run it. The package includes a systemd unit (`tailscaled.service`), which starts the daemon with the `PORT` and `FLAGS` it reads from `/etc/default/tailscaled`. The default `PORT` is `41641` (UDP). Enable the service with the following command.

```console
$ sudo systemctl enable --now tailscaled
```

## Homebrew

Homebrew on macOS and Linux has a formula named `tailscale` (the command-line-only version). The macOS menu bar app is distributed separately as the cask `tailscale-app`.

```console
$ brew install tailscale
$ brew install --cask tailscale-app
```

## Docker image

The official image `tailscale/tailscale` is on Docker Hub. Use it when you want a container to join a tailnet ([Add a container to a tailnet](../recipes/container.md)).

## Building from source

If you have Go, you can build from the repository yourself. To embed the release version and commit information in the binary, use `build_dist.sh` from the repository rather than `go install`. The examples in this book use binaries built this way from the v1.104.7 tag.

```console
$ git clone --branch v1.104.7 https://github.com/tailscale/tailscale
$ cd tailscale
$ ./build_dist.sh -o tailscale tailscale.com/cmd/tailscale
$ ./build_dist.sh -o tailscaled tailscale.com/cmd/tailscaled
```

## Checking the installation

Once it is installed, check the version with `tailscale version`. `tailscaled --version` prints the same information.

```console
$ tailscale version
1.104.7
  tailscale commit: cbc74fe48ef1b1649f69a4d9a602319427e25102
  long version: 1.104.7-tcbc74fe48
  go version: go1.27.4
$ tailscaled --version
1.104.7
  tailscale commit: cbc74fe48ef1b1649f69a4d9a602319427e25102
  long version: 1.104.7-tcbc74fe48
  go version: go1.27.4
```

If the daemon is not running, the `tailscale` command has nothing to connect to and prints a message saying so. The following example was run in a container before `tailscaled` was started.

```console
$ tailscale status
failed to connect to local tailscaled; it doesn't appear to be running
```

## Installing shell completion

`tailscale completion <shell>` writes a completion script to standard output. For Bash, write it out to `/etc/bash_completion.d/tailscale`.

```console
$ tailscale completion bash | sudo tee /etc/bash_completion.d/tailscale > /dev/null
```

There is also output for Zsh, Fish, and PowerShell, and `tailscale completion --help` explains how to load it.
