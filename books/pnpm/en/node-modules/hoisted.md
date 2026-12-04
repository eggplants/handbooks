# `nodeLinker`: use the same flat layout as `npm`

Some tools and environments do not handle symlinks well: serverless environments that cannot hold symlinks, or cases where Node.js runs with `--preserve-symlinks`, for example. In those cases you can make `node_modules` flat, the same as npm's. Write `nodeLinker: hoisted` in `pnpm-workspace.yaml`.

```console
$ cat pnpm-workspace.yaml
nodeLinker: hoisted
$ pnpm install
[WARN] The modules directory at "/home/alice/work/hello/node_modules" has to be recreated. This modules directory was created using a different node-linker value.
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done
Done in 14ms using pnpm v12.23.0
$ ls -l node_modules | head -4
total 0
drwxrwxr-x 3 alice alice 120 Dec  3 00:35 debug
drwxrwxr-x 2 alice alice 120 Dec  3 00:35 ms
drwxrwxr-x 5 alice alice 360 Dec  3 00:35 prettier
```

The three entries at the top level are now real directories, not symlinks. The `ms` that `debug` depends on is at the top level as well, so the `src/days.js` that failed in [Undeclared dependencies cannot be imported](strict.md) now runs even though `ms` is not in `package.json`.

```console
$ node src/days.js
172800000
```

The files inside the directories are still hard links from the store. Only the layout becomes flat; the mechanism that shares the store and saves disk space does not change.

## Values of `nodeLinker`

| Value | Shape of `node_modules` |
|---|---|
| `isolated` | pnpm's layout, which uses the virtual store and symlinks (default) |
| `hoisted` | The same flat layout as npm and Yarn Classic |
| `pnp` | Does not create `node_modules`; writes Yarn's Plug'n'Play `.pnp.cjs` |
| `loaded` | An experimental layout. Loads packages directly from the store |

With `hoisted`, you give up pnpm's advantage of catching phantom dependencies. If only some packages cannot handle links, it is better to leave `nodeLinker` as `isolated` and hoist just those packages to the top level with `publicHoistPattern`.
