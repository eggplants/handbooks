# `mise outdated` / `mise upgrade`: bring tools up to date

mise keeps using a version once it is installed. Even when a new patch release comes out, mise uses what is on your machine as long as it matches the request. It is an advantage that your environment does not change on its own, but if you leave it alone, it stays out of date. You decide when to update, and you do it yourself.

## `mise outdated`: check for newer versions

Suppose that for `node = "22"` in `~/src/api`, you have 22.23.4 installed.

```console
$ mise ls --current node
node  22.23.4  ~/src/api/mise.toml  22
$ mise outdated
node  22  22.23.4  22.23.5 ~/src/api/mise.toml
```

From the left, the columns are the tool, the request in the config, the current version, the latest version within the request, and the config file. You can see that 22.23.5 exists within the range of the request `22`.

Newer versions beyond the range of the request are shown if you add `--bump`.

```console
$ mise outdated --bump
node  22   22.23.4  26   26.13.1 ~/src/api/mise.toml
jq    1.7  1.7      1.8  1.8.2   ~/src/api/mise.toml
```

The fourth column is the request that would be written to the config when you update.

## `mise upgrade`: update within the request

`mise upgrade` installs the latest version within the range of the request. It does not rewrite `mise.toml`. You can check first with `--dry-run`.

```console
$ mise upgrade --dry-run
mise WARN  newer npm:prettier release 3.10.2 (released 2026-12-03, eligible 2026-12-10 17:35 JST) ignored by minimum_release_age (7d); latest eligible release is 3.10.1
Would schedule node@22.23.4 for pruning after 24h
Would install node@22.23.5
```

If you pass a tool name, only that tool is updated. If you do not, every tool in the config is a target.

```console
$ mise upgrade node
mise by @jdx – installing 1 tool
mise node@22.23.5 v22.23.5
mise node@22.23.5 10.9.9
mise ✓ node@22.23.5  999ms  node-v22.23.5-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 999ms

Upgraded 1 tool:
  node 22.23.4 → 22.23.5
```

(Some lines that were printed while the versions were being resolved are omitted from the output.)

The old version that was replaced is not deleted right away. A running program may be using it, so it is recorded as scheduled for deletion after a while.

```console
$ mise ls node
node  22.23.4 (pruned in 1d)
node  22.23.5                 ~/src/api/mise.toml  22
node  24.22.3
node  26.13.1
```

To delete it immediately, add `--prune`; to keep it, add `--no-prune`.

If the project has a lockfile, `mise upgrade` also rewrites the record in `mise.lock` to the new version.

## `--bump`: raise the request itself

When you want to rewrite the request, as when moving to a new major version, add `--bump`.

```console
$ mise upgrade --bump jq
mise by @jdx – installing 1 tool
mise ✓ jq@1.8.2  1.4s  jq-linux-amd64
mise ████████████████ 1/1 · installed 1 tool in 1.4s

Upgraded 1 tool:
  jq 1.7 → 1.8.2
$ cat mise.toml
[tools]
node = "22"
jq = "1.8"
"npm:prettier" = "latest"
"github:casey/just" = "latest"
```

The rewritten request has the same precision as the original. `1.7` becomes `1.8`, `22` becomes `26`, and an exact version such as `22.23.4` becomes the latest exact version.

## `minimum_release_age`: avoid versions that were just published

The `--dry-run` warning above says that prettier 3.10.2 was found but not chosen because it was published only recently. When mise picks a version from a request, it removes recently published versions from the candidates. This leaves time for a malicious release to be noticed and withdrawn before it reaches you.

If you set nothing, the versions removed are those published within the last 24 hours. You can change this period with `minimum_release_age`. The examples in this book were run in an environment where it is set to 7 days.

```console
$ mise settings set minimum_release_age 7d
```

Besides a duration such as `7d`, you can write a date such as `2026-06-01`. Setting it to `0s` turns this mechanism off.

Versions are removed only where mise has to choose a version, as with `24` or `latest`. The following are not affected.

- A request that spells out an exact version, such as `node@24.23.0`
- A version recorded in the lockfile
- A version that is already installed and matches the request

You can also set the period per tool. For a tool where you want new versions early, such as a security scanner, shorten the period for that tool only.

```toml
[settings]
minimum_release_age = "7d"

[tools.trivy]
version = "latest"
minimum_release_age = "1d"
```

**A version whose publication date is unknown is not removed.** For a tool whose backend cannot get publication dates, mise installs the version and prints a warning that it could not check the period.

## `mise self-update`: update `mise` itself

`mise upgrade` updates tools, not mise itself. Update a mise installed with the install script by running `mise self-update`, and one installed with a package manager through that package manager. `mise self-update` also avoids releases that were just published.
