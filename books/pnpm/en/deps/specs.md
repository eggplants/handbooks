# Version specifiers and package sources

If you pass only a name to `pnpm add`, the version that the `latest` tag points to on the npm registry is installed and written to `package.json` with a `^`. Add `@` after the name to specify a version, a range, or a tag.

| Syntax | What gets installed |
|---|---|
| `pnpm add ms` | The version of the `latest` tag |
| `pnpm add ms@2` | The newest 2.x |
| `pnpm add ms@2.1.3` | 2.1.3 |
| `pnpm add ms@"^2.0.0"` | The newest version within the range |
| `pnpm add ms@beta` | The version of the `beta` tag |

With any of these forms, a version that was published less than `minimumReleaseAge` ago is not chosen ([`minimumReleaseAge`: avoid freshly published versions](../security/release-age.md)).

Even if you specify a range such as `ms@2`, `package.json` gets the chosen version with a `^`.

```console
$ pnpm add ms@2
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 12ms using pnpm v12.23.0
```

In this example, `"ms": "^2.1.3"` is added to `package.json`.

## `-E`: write without `^`

With `-E` (`--save-exact`), pnpm writes the version itself instead of a range.

```console
$ pnpm add -E picocolors
✓ Lockfile passes supply-chain policies (verified 4m ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

dependencies:
+ picocolors 1.1.1

Done in 128ms using pnpm v12.23.0
```

`package.json` gets `"picocolors": "1.1.1"`. To make `-E` the default, put `saveExact: true` in `pnpm-workspace.yaml`. To use `~` (a range that allows only patch version updates) instead of `^`, write `savePrefix: "~"`.

## `npm:`: install under a different name

Write `<alias>@npm:<package>@<version>` to install a package under a different name. Use it when you want to use two major versions of the same package side by side, or when you want a forked package to be loaded under the original name.

```console
$ pnpm add ms-legacy@npm:ms@2.0.0
✓ Lockfile passes supply-chain policies (verified 22ms ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

dependencies:
+ ms-legacy <- ms 2.0.0 (2.1.3 is available)

Done in 64ms using pnpm v12.23.0
```

`package.json` gets `"ms-legacy": "npm:ms@2.0.0"`, and your code can load it with `import ms from "ms-legacy"`.

## `jsr:`: install a JSR package

Specify a package from JSR (<https://jsr.io>) by prefixing its name with `jsr:`.

```console
$ pnpm add jsr:@std/path@1
✓ Lockfile passes supply-chain policies (verified 300ms ago)
Packages: +2
++
Progress: resolved 2, reused 1, downloaded 2, added 2, done

dependencies:
+ @std/path <- @jsr/std__path 1.1.6

Done in 535ms using pnpm v12.23.0
```

`package.json` gets `"@std/path": "jsr:^1.1.6"`. JSR also serves packages under the name `@jsr/<scope>__<name>` through an npm-compatible registry, and pnpm installs that package under the name `@std/path`.

## Git repositories

Specify a GitHub repository as `github:<owner>/<repository>`. After `#` you can write a tag, a branch, or a commit.

```console
$ pnpm add github:debug-js/debug#4.4.3
[WARN] Replaced "debug" ("^4.4.3") with "github:debug-js/debug#4.4.3" from a different source.
✓ Lockfile passes supply-chain policies (verified 6m ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 2, downloaded 0, added 1, done
Done in 2.1s using pnpm v12.23.0
$ grep debug package.json
    "debug": "github:debug-js/debug#4.4.3"
```

The warning on the first line appeared because the `debug` that was already installed from the registry was replaced with the `debug` from Git. `gitlab:` and `bitbucket:` work the same way. For other hosts, use a URL that starts with `git+https://` or `git+ssh://`.

Repositories on GitHub, GitLab, and Bitbucket are resolved as HTTPS URLs however you specify them, and the lockfile never records an SSH URL. To fetch a private repository over SSH, rewrite the URL in the machine's Git rather than in the project.

```console
$ git config --global url."git@github.com:".insteadOf https://github.com/
```

pnpm leaves Git operations to the `git` command, so this rewrite takes effect as it is.

## Local directories

To use a package that you are developing in a neighboring directory, pass its path. If you pass the path as it is, it is recorded as `link:`, and `node_modules` gets a symlink to that directory. Changes you make in the original directory are visible to the project right away.

```console
$ pnpm add ../greet
✓ Lockfile passes supply-chain policies (verified 6m ago)
Already up to date
Progress: resolved 0, reused 1, downloaded 0, added 0, done

dependencies:
+ greet <- ../greet

Done in 12ms using pnpm v12.23.0
$ ls -l node_modules/greet
lrwxrwxrwx 1 alice alice 11 Dec  3 00:37 node_modules/greet -> ../../greet
```

With `file:`, pnpm imports the directory into the virtual store as a package and installs its dependencies too. It is treated like a package installed from the npm registry, but changes in the original directory are not reflected until you run `pnpm install`.

```console
$ pnpm add file:../greet
[WARN] Replaced "greet" ("link:../greet") with "file:../greet" from a different source.
✓ Lockfile passes supply-chain policies (verified 28ms ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 0, added 1, done

dependencies:
- greet 0.1.0
+ greet file:../greet

Done in 13ms using pnpm v12.23.0
$ ls -l node_modules/greet
lrwxrwxrwx 1 alice alice 44 Dec  3 00:37 node_modules/greet -> .pnpm/greet@file+..+greet/node_modules/greet
```

You can also pass the path of a `.tgz` file or the URL of a tarball that starts with `https://`.

## Blocking Git and URL sources in transitive dependencies

Unlike the registry, a Git repository or a tarball URL makes it hard to notice when the contents are swapped later. By default, pnpm allows these sources for direct dependencies and does not allow them for transitive dependencies (`blockExoticSubdeps: true`). The `exotic` package below has `"debug": "github:debug-js/debug#4.4.3"` in its `dependencies`. If you add it as a dependency, the installation fails.

```console
$ pnpm add file:../exotic
✓ Lockfile passes supply-chain policies (verified 1m ago)
Error: ERR_PNPM_EXOTIC_SUBDEP

  × adding a new package
  ╰─▶ Failed to resolve dependency tree: Exotic dependency "debug" (resolved via git-repository) is not allowed in subdependencies when blockExoticSubdeps is enabled
```

Until the dependency stops using a Git URL, the quickest fix is to replace it with a registry version using `overrides` ([`overrides`: replace a dependency's version](../fix/overrides.md)).
