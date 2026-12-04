# `allowBuilds`: allow a dependency's build scripts

The `package.json` of a dependency can contain scripts that run at installation time (`preinstall`, `install`, and `postinstall`). The mechanism exists to build native addons or to prepare an executable that suits the OS, but it has also been an entry point through which hijacked packages run malware. npm runs these scripts by default. pnpm runs them only for packages you have allowed.

## When you meet a build script you have not allowed

If you add `esbuild`, which has a build script, `pnpm add` installs the dependency and then ends with an error.

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 3, downloaded 2, added 2, done

devDependencies:
+ esbuild 0.28.2

Error: ERR_PNPM_IGNORED_BUILDS

  × adding a new package
  ╰─▶ Ignored build scripts: esbuild@0.28.2
  help: Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
$ git status --short
 M package.json
 M pnpm-lock.yaml
```

**Even though the command ends with an error, `package.json` and the lockfile have been rewritten.** `esbuild` is installed; only its build script has not run. Until you decide on the permission, `pnpm install` also ends with the same error. `pnpm ignored-builds` shows which packages' scripts were stopped.

```console
$ pnpm ignored-builds
Automatically ignored builds during installation:
  esbuild
hint: To allow the execution of build scripts for a package, add its name to "allowBuilds" and set to "true", then run "pnpm rebuild".
hint: For example:
hint: allowBuilds:
hint:   esbuild: true
hint: If you don't want to build a package, set it to "false" instead.
```

## Allowing and refusing

If you pass a package name to `pnpm approve-builds`, it writes the permission into `allowBuilds` in `pnpm-workspace.yaml` and runs that package's build script.

```console
$ pnpm approve-builds esbuild
✓ Lockfile passes supply-chain policies (verified 48ms ago)
Already up to date
.../esbuild@0.28.2/node_modules/esbuild postinstall$ node install.js
.../esbuild@0.28.2/node_modules/esbuild postinstall: Done
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 156ms ago)
Lockfile is up to date, resolution step is skipped
Done in 9ms using pnpm v12.23.0
```

Commit `pnpm-workspace.yaml`. The permission is a project setting, so the same packages' scripts, and only those, run on other machines and in CI.

If a package works without running its build script, refuse it by putting `!` before the name. The refusal is also recorded in `allowBuilds` as `false`, and the error no longer occurs.

```console
$ pnpm approve-builds '!esbuild'
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: false
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 51ms ago)
Lockfile is up to date, resolution step is skipped
Already up to date
Done in 17ms using pnpm v12.23.0
```

If you run `pnpm approve-builds` in a terminal without a name, the packages awaiting approval are listed and you can pick the ones to allow. Those you do not pick count as refused.

## Allowing when you add

If you know that the package you are adding has a build script, add `--allow-build` to `pnpm add`. pnpm writes the permission before it installs, so no error occurs.

```console
$ pnpm add -D esbuild --allow-build=esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ esbuild 0.28.2

Done in 46ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
allowBuilds:
  esbuild: true
```

## Writing `allowBuilds`

A key of `allowBuilds` can be a name or a name with a version. If you add a version, you have to review the package again when it moves up from the version you allowed.

```yaml
allowBuilds:
  esbuild: true
  core-js: false
  sharp@0.34.5: true
```

A package installed from a Git repository cannot be allowed by name alone. Use `<name>@<repository URL>` as the key.

To run the build again after allowing it, run `pnpm rebuild <name>`.

```console
$ pnpm rebuild esbuild
✓ Lockfile passes supply-chain policies (verified 10s ago)
Already up to date
.../esbuild@0.28.2/node_modules/esbuild postinstall$ node install.js
.../esbuild@0.28.2/node_modules/esbuild postinstall: Done
Done in 89ms using pnpm v12.23.0
```

## Warning instead of failing

With `strictDepBuilds: false`, the installation succeeds even if there are build scripts that you have not allowed. The scripts that were stopped are listed at the end.

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 7m ago)
Packages: +2
++
Progress: resolved 2, reused 5, downloaded 0, added 2, done

devDependencies:
+ esbuild 0.28.2

Packages awaiting approval:
  esbuild  build

Run "pnpm approve" to review the packages awaiting approval.
Done in 43ms using pnpm v12.23.0
```

You can also see the packages awaiting approval with `pnpm permissions list`. `pnpm approve` is a command that decides permissions, like `pnpm approve-builds`.

```console
$ pnpm permissions list
Awaiting approval:
  esbuild  build

Run "pnpm approve" to review the packages awaiting approval.
```

There is also a setting, `dangerouslyAllowAllBuilds: true`, that allows the build scripts of all dependencies. As the name says, it is dangerous: it runs the scripts of every dependency, whether it is installed now, comes in later, or has been hijacked.

| Setting | Default | Description |
|---|---|---|
| `allowBuilds` | none | Allow (`true`) or refuse (`false`) per package |
| `strictDepBuilds` | `true` | Fails the installation if there is a build script that is neither allowed nor refused |
| `dangerouslyAllowAllBuilds` | `false` | Runs all build scripts except those you refused |
| `ignoreScripts` | `false` | Runs no scripts at all, including the project's own |
