# `pnpm add`: add a dependency

To start a new project, you first need a `package.json`. `pnpm init` writes a `package.json` in the current directory.

```console
$ mkdir hello && cd hello
$ pnpm init
Wrote to /home/alice/hello/package.json

{
  "name": "hello",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "keywords": [],
  "author": "",
  "license": "ISC",
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.23.0",
      "onFail": "download"
    }
  },
  "packageManager": "pnpm@12.23.0",
  "type": "module"
}
```

Compared with what `npm init -y` writes in npm 11, there are two differences. One is the `devEngines.packageManager` and `packageManager` fields, where pnpm records the pnpm version that this project uses. When a different version of pnpm runs on another machine, it downloads the recorded version and switches to it. The other is `"type"`: where npm writes `"commonjs"`, pnpm writes `"module"`, so `.js` files are loaded as ES modules.

**The pnpm version that `pnpm init` writes is not always the version you are running.** pnpm checks the `latest` tag on the npm registry and writes that version if it is newer than the running one. [`devEngines.packageManager`: pin the `pnpm` version](../versions/package-manager.md) explains this pinning mechanism.

## Adding a dependency

When you pass a package name to `pnpm add`, pnpm picks the latest version, writes it to `dependencies`, and installs it into `node_modules`.

```console
$ pnpm add debug
Progress: resolved 0, reused 0, downloaded 1, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +2
++
Progress: resolved 2, reused 0, downloaded 2, added 2, done

dependencies:
+ debug 4.4.3

Done in 151ms using pnpm v12.23.0
```

`Packages: +2` is the number of packages added to `node_modules`. There are two because `debug` depends on `ms`. The `dependencies:` section at the end lists only the direct dependencies that were written to `package.json`.

Tools that you use only during development go into `devDependencies` when you add `-D` (`--save-dev`).

```console
$ pnpm add -D prettier
✓ Lockfile passes supply-chain policies (verified 4s ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

devDependencies:
+ prettier 3.10.1

Done in 295ms using pnpm v12.23.0
```

The first line is the result of checking whether the dependencies recorded in the lockfile meet conditions such as the number of days since publication ([Protecting yourself from dependencies](../security/README.md)).

After you add the two packages, the end of `package.json` looks like this.

```json
  "dependencies": {
    "debug": "^4.4.3"
  },
  "devDependencies": {
    "prettier": "^3.10.1"
  }
```

The versions get a `^` prefix. `^4.4.3` is the range "4.4.3 or later but below 5.0.0", and running `pnpm update` later moves to a newer version within that range.

## Common options for adding

| Option | Where it writes, and how |
|---|---|
| none, `-P`, `--save-prod` | `dependencies` |
| `-D`, `--save-dev` | `devDependencies` |
| `-O`, `--save-optional` | `optionalDependencies` |
| `-E`, `--save-exact` | Writes the version as it is, without `^` |
| `-g`, `--global` | Installs globally instead of in the project |

How to add a specific version, and how to use a Git repository or a local directory as a dependency, is covered in [Version specifiers and package sources](../deps/specs.md).
