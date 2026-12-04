# The store and hard links

Even if three projects use the same version of `ms`, there is only one `index.js` of `ms` on the disk. `pnpm store path` shows where the store is.

```console
$ pnpm store path
/home/alice/.local/share/pnpm/store/v11
```

The store is a directory where package files are kept under names derived from the hash of their contents. Because the contents decide the location, files with identical contents are stored once, no matter which package or version they come from. When a package's version goes up, only the files that changed are added.

If you run `stat` on the `index.js` of `ms` in two projects, `hello` and `other`, the inode number (the second column) is the same. The first column is the number of hard links: the file in the store plus the files inside the projects' `node_modules`. It is 4 here because the example machine has one more project that uses the same `ms`.

```console
$ stat -c "%h %i %n" node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
4 13606 node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
4 13606 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
```

A hard link only gives the same file another name, so adding projects barely increases disk usage. Downloads cover only the files that are not yet in the store, so installs from the second one on are fast.

By default, the store is at `$PNPM_HOME/store` if the environment variable `PNPM_HOME` is set. If it is not, the default is `~/.local/share/pnpm/store` on Linux (`$XDG_DATA_HOME/pnpm/store` if `XDG_DATA_HOME` is set), `~/Library/pnpm/store` on macOS, and `~/AppData/Local/pnpm/store` on Windows. You can change it with the `storeDir` setting.

## When hard links are not possible

A hard link can be made only within the same file system. If the project is on a different disk from the store, pnpm copies the files. `packageImportMethod` decides how files are imported, and its default, `auto`, tries a hard link, then a clone (copy-on-write), then a copy on Linux and Windows. On macOS it tries a clone first.

| Value | How files are imported |
|---|---|
| `auto` | Tries the available methods in order (default) |
| `hardlink` | Hard link |
| `clone` | Clone. Works on copy-on-write file systems such as btrfs and APFS |
| `clone-or-copy` | Tries a clone, and copies if that is not possible |
| `copy` | Copy |

## Do not edit files in `node_modules`

**Because these are hard links, editing a file in `node_modules` also changes the file in the store and in every other project that uses the same file.** If you add a line `// edited` to the end of `node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js` in `hello` for debugging, the same line shows up in the `ms` of the `other` project. `pnpm store status` tells you whether a file was modified.

```console
$ tail -n 1 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
// edited
$ pnpm store status
Error: ERR_PNPM_MODIFIED_DEPENDENCY

  × Packages in the store have been mutated
  │ These packages are modified:
  │ ms@2.1.3
```

When you run `pnpm install --force`, pnpm imports the packages again and writes the original contents back into the damaged files. Because it writes back to the same file, running it in `hello` alone also restores the `ms` in `other`.

```console
$ pnpm install --force
✓ Lockfile passes supply-chain policies (verified 5m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 2, downloaded 1, added 3, done
Done in 80ms using pnpm v12.23.0
$ pnpm store status
Packages in the store are untouched
$ tail -n 1 ../other/node_modules/.pnpm/ms@2.1.3/node_modules/ms/index.js
}
```

If you want to fix a dependency's code, use `pnpm patch` instead of touching `node_modules` directly ([`pnpm patch`: patch a dependency](../fix/patch.md)).

## `pnpm store prune`: remove unused packages

pnpm does not remove packages from the store automatically. When you update dependencies or delete projects, packages that no project uses anymore stay in the store. `pnpm store prune` removes them.

```console
$ pnpm store prune
Removed all cached metadata files
Removed 18 files (11591296 bytes)
Removed 4 packages
```

pnpm remembers which projects use which packages through links that it keeps in the `projects` directory inside the store. If a removed package is needed again later, pnpm simply downloads it again, so running `prune` does not break a project. However, you would download packages again every time you switch branches and go back to older dependencies, so it is not something to run frequently.
