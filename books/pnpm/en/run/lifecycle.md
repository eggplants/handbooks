# Lifecycle scripts

You may want to delete old build artifacts before `build` and clean up afterwards. Like npm, pnpm runs scripts whose names carry the prefix `pre` or `post` before and after. Run `pnpm build` in a project that has `prebuild` and `postbuild` around `build`.

```json
    "prebuild": "echo clean dist",
    "build": "echo build $npm_package_name@$npm_package_version",
    "postbuild": "echo build done",
```

```console
$ pnpm build
$ echo clean dist
clean dist
$ echo build $npm_package_name@$npm_package_version
build hello@1.0.0
$ echo build done
build done
```

If you do not want `pre` and `post` scripts to run, write `enablePrePostScripts: false` in `pnpm-workspace.yaml`. Then only `build` runs.

```console
$ pnpm build
$ echo build $npm_package_name@$npm_package_version
build hello@1.0.0
```

## Scripts that run during installation

Of the scripts written in the project's own `package.json`, `pnpm install` runs `preinstall`, `install`, `postinstall`, `preprepare`, `prepare`, and `postprepare`, in this order. With `--prod`, or when you install a specified package, it runs only `preinstall`, `install`, and `postinstall`.

```console
$ pnpm install --force
✓ Lockfile passes supply-chain policies (verified 6m ago)
Lockfile is up to date, resolution step is skipped
Packages: +9
+++++++++
Progress: resolved 9, reused 9, downloaded 0, added 9, done
. postinstall$ echo postinstall in $INIT_CWD
. postinstall: postinstall in /home/alice/work/hello
. postinstall: Done
. prepare$ echo prepare: $npm_lifecycle_event
. prepare: prepare: prepare
. prepare: Done
Done in 16ms using pnpm v12.23.0
```

The `.` at the start of a line is the location of the package whose script ran, which here is the project root. The project's own scripts are ones you wrote yourself, so they run without any permission. The `postinstall` and similar scripts of dependency packages are treated differently and run only for packages you have allowed ([`allowBuilds`: allow a dependency's build scripts](../security/builds.md)).

A script named `pnpm:devPreinstall` runs before the dependencies are installed when you run `pnpm install` in the root project. It does not run when the package is installed as a dependency.

## Environment variables passed to scripts

Inside a script, several environment variables with the same names as in npm are available.

| Variable | Content |
|---|---|
| `npm_package_name`, `npm_package_version` | `name` and `version` in `package.json` |
| `npm_lifecycle_event` | The name of the running script (`postinstall`, for example) |
| `npm_lifecycle_script` | The command of the running script |
| `npm_package_json` | The path to `package.json` |
| `INIT_CWD` | The directory where pnpm was started |
| `PNPM_SCRIPT_SRC_DIR` | The directory of the package that has the script |
| `npm_execpath` | The path to the running pnpm |

**Unlike npm, pnpm does not pass settings to scripts as `npm_config_*` environment variables.** Scripts and build tools that read npm settings from environment variables cannot receive those values under pnpm. If you need them, set the environment variables yourself, as in `npm_config_target_arch=x64 pnpm install`.

## Scripts whose names start with `.`

A script whose name starts with `.` is a hidden script. It does not appear in the `pnpm run` list and cannot be run directly. Use it as a building block that other scripts call. The following example is a project with `.helper` and `uses-helper`, which calls it.

```json
    ".helper": "echo hidden",
    "uses-helper": "pnpm run .helper"
```

```console
$ pnpm run .helper
Error: ERR_PNPM_HIDDEN_SCRIPT

  × Script ".helper" is hidden and cannot be run directly
  help: Scripts starting with "." are hidden and can only be called from other scripts.
$ pnpm uses-helper
$ pnpm run .helper
$ echo hidden
hidden
```
