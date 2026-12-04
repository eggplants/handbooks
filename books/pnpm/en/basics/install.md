# `pnpm install`: install from the lockfile

Right after you clone a repository, there is no `node_modules`. `pnpm install` reads `package.json` and `pnpm-lock.yaml` and builds `node_modules` with the versions recorded in the lockfile.

```console
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done

dependencies:
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 12ms using pnpm v12.23.0
```

The second line, `Lockfile is up to date, resolution step is skipped`, means that the lockfile did not conflict with `package.json`, so pnpm used it without deciding again which versions to install. Even if the registry has a newer version of `debug`, the 4.4.3 in the lockfile is installed. The same lockfile produces the same `node_modules` on any machine.

If `node_modules` already matches the lockfile, pnpm does nothing.

```console
$ pnpm install
Already up to date
Done in 2ms using pnpm v12.23.0
```

If you run `pnpm install` after editing `package.json` by hand, pnpm chooses versions for the missing dependencies and updates the lockfile. This also brings `node_modules` and the lockfile up to date when you wrote a dependency without using `pnpm add`.

## `--frozen-lockfile`: do not modify the lockfile

In CI, if the lockfile disagrees with `package.json`, you want the build to fail rather than update it silently. With `--frozen-lockfile`, pnpm does not modify the lockfile and reports an error if they disagree. In the following example, `ms` was added to `package.json` and committed without updating the lockfile.

```console
$ pnpm install --frozen-lockfile
Error: ERR_PNPM_OUTDATED_LOCKFILE

  × installing dependencies
  ╰─▶ Cannot install with "frozen-lockfile" because pnpm-lock.yaml is not up to date with package.json.

        Failure reason:
        specifiers in the lockfile don't match specifiers in package.json:
      * in importers["."]:
      * 1 dependency was added: ms@^2.1.3
  help: Regenerate the lockfile with `pnpm install --lockfile-only` so that pnpm-lock.yaml reflects the current package.json, then re-run `pnpm install --frozen-lockfile`.
```

**On CI, you get the same behavior without `--frozen-lockfile`.** pnpm recognizes CI from environment variables such as `CI`, and when a lockfile exists it makes `--frozen-lockfile` the default.

```console
$ CI=true pnpm install
Error: ERR_PNPM_OUTDATED_LOCKFILE

  × installing dependencies
  ╰─▶ Cannot install with "frozen-lockfile" because pnpm-lock.yaml is not up to date with package.json.

        Failure reason:
        specifiers in the lockfile don't match specifiers in package.json:
      * in importers["."]:
      * 1 dependency was added: ms@^2.1.3
  help: Regenerate the lockfile with `pnpm install --lockfile-only` so that pnpm-lock.yaml reflects the current package.json, then re-run `pnpm install --frozen-lockfile`.
```

To allow lockfile updates on CI, add `--no-frozen-lockfile`. To turn off the CI detection itself, set `CI=false`.

`pnpm ci` deletes `node_modules` and then reinstalls with `--frozen-lockfile`. It corresponds to npm's `npm ci`.

## `--prod`: skip `devDependencies`

A production server or container image does not need testing or formatting tools. With `--prod` (`-P`), pnpm does not install `devDependencies` and removes them if they are already installed.

```console
$ pnpm install --prod
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Packages: -1
-

devDependencies:
- prettier 3.10.1

Done in 11ms using pnpm v12.23.0
$ ls node_modules
debug
```

If you run `pnpm install` again without `--prod`, the `devDependencies` come back.

## Common options

| Option | Description |
|---|---|
| `--frozen-lockfile` | Does not modify the lockfile. A mismatch is an error |
| `--no-frozen-lockfile` | Allows lockfile updates even on CI |
| `--prod`, `-P` | Does not install `devDependencies` |
| `--offline` | Uses only the packages in the store and does not go out to the network |
| `--prefer-offline` | Uses cached metadata even if it is stale, and fetches only what is missing |
| `--lockfile-only` | Updates only the lockfile without touching `node_modules` |
| `--dry-run` | Only shows what would change and writes nothing |
