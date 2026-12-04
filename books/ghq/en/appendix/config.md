# Settings and environment variables

You write all of ghq's settings as Git settings. Write them with `git config --global`, or edit `~/.gitconfig` directly.

## Git settings

| Key | Default | Description |
|---|---|---|
| `ghq.root` | `~/ghq` | The root. If you write several, the last value becomes the primary root |
| `ghq.<url>.root` | None | The root for repositories that match the URL |
| `ghq.<url>.vcs` | None | The VCS for repositories that match the URL |
| `ghq.user` | None | The username used to fill in the owner |
| `ghq.completeUser` | `true` | If `false`, `ghq get` also uses the repository name as the owner |
| `ghq.defaultHost` | `github.com` | The host filled in when the host is omitted |

`ghq get` gets Git repositories with `git clone`, so Git's own settings apply as they are. For example, if you set Git's `clone.defaultRemoteName`, the name of the remote in cloned repositories changes from `origin`.

## Environment variables

| Variable | Description |
|---|---|
| `GHQ_ROOT` | The root to use instead of the Git settings. You can write several, separated by `:` (`;` on Windows) |
| `NO_COLOR` | If set to a non-empty value, ghq does not color its log |
| `GITHUB_USER` | The GitHub username used to fill in the owner |
| `USER`, `USERNAME` | The last candidate when filling in the owner (`USERNAME` is for Windows) |
| `SHELL`, `COMSPEC` | The shell started by `--look` (`COMSPEC` is for Windows) |
| `GHQ_LOOK` | In the shell started by `--look`, ghq sets this to the repository's relative path |
| `AWS_REGION`, `AWS_DEFAULT_REGION` | The region used when an AWS CodeCommit URL omits the region |
