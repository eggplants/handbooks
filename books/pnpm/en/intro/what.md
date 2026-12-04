# What `pnpm` is

pnpm is a command-line tool that manages Node.js packages. Like npm and Yarn, it fetches the dependencies listed in `package.json` from a registry, lays them out in `node_modules`, and runs the commands written in `scripts`. The name is short for "performant npm". The project started in 2016 and is now developed mainly by Zoltan Kochan (<https://github.com/pnpm/pnpm>). It is released under the MIT license.

Up to pnpm 11, pnpm was a JavaScript program that ran on Node.js; pnpm 12 was rewritten in Rust. It is distributed as a single executable for each OS and CPU, and pnpm itself runs without Node.js.

## One copy of each package per machine

When you run `pnpm add` in a project, pnpm downloads the package into the store and links it from there into `node_modules`. The store is a single directory per machine, and its location appears on the `Content-addressable store is at:` line.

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

`debug` depends on `ms`, so two packages are installed. If you add the same version of `debug` in another project, nothing is downloaded this time. `reused 2, downloaded 0` on the last `Progress` line shows that both packages were reused from the store.

```console
$ pnpm add debug
Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +2
++
Progress: resolved 2, reused 2, downloaded 0, added 2, done

dependencies:
+ debug 4.4.3

Done in 10ms using pnpm v12.23.0
```

The files in the store and the files in `node_modules` are hard links, so the second project uses almost no disk space. [The store and hard links](../node-modules/store.md) explains how this works.

## What is blocked by default

By default, pnpm stops several things that npm lets through silently.

- Packages that are not listed in `package.json` cannot be imported from the project's code ([Undeclared dependencies cannot be imported](../node-modules/strict.md)).
- Build scripts of dependencies (`postinstall` and the like) run only for packages you have allowed ([`allowBuilds`: allow a dependency's build scripts](../security/builds.md)).
- Versions published less than 1 day (1440 minutes) ago are not considered for installation ([`minimumReleaseAge`: avoid freshly published versions](../security/release-age.md)).

You may run into the second one soon after moving from npm. If you add `esbuild`, which has a build script, `package.json` and the lockfile are updated, but the command ends with an error.

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 8s ago)
Packages: +2
++
Progress: resolved 2, reused 1, downloaded 2, added 2, done

devDependencies:
+ esbuild 0.28.2

Error: ERR_PNPM_IGNORED_BUILDS

  × adding a new package
  ╰─▶ Ignored build scripts: esbuild@0.28.2
  help: Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
```

If you allow it with `pnpm approve-builds esbuild`, pnpm records the permission in `pnpm-workspace.yaml` and runs the build script of `esbuild`.

## Equivalents of `npm` commands

The commands you use every day have almost the same form as npm's. The differences are that the command to add a package is `add`, not `install`, and that you can call a script without `run`.

| npm | pnpm |
|---|---|
| `npm install` | `pnpm install` |
| `npm install <pkg>` | `pnpm add <pkg>` |
| `npm install -D <pkg>` | `pnpm add -D <pkg>` |
| `npm uninstall <pkg>` | `pnpm remove <pkg>` |
| `npm update` | `pnpm update` |
| `npm run <script>` | `pnpm <script>` or `pnpm run <script>` |
| `npm exec <cmd>`, `npx <cmd>` | `pnpm exec <cmd>`, `pnx <cmd>` |
| `npm ci` | `pnpm ci` or `pnpm install --frozen-lockfile` |

`pnpm` also has a short alias, `pn`, which you can use as in `pn add debug`.

Unlike npm, pnpm checks each option. If you pass an option that the command does not have, pnpm reports an error instead of ignoring it, and it suggests a similarly spelled option when there is one.

```console
$ pnpm add debug --save-exactly
error: unexpected argument '--save-exactly' found

  tip: a similar argument exists: '--save-exact'

Usage: pnpm add --save-exact <PACKAGE_NAMES>...

For more information, try '--help'.
```
