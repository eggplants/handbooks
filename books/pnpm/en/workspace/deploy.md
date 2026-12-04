# `pnpm deploy`: extract a single project

You want to put `@acme/cli` on a server. Taking the whole repository would work, but you would also be carrying the other apps and the development tools. You want only `@acme/cli` and what it uses gathered in one directory.

`pnpm deploy` copies the files of the one project you select into the directory you specify and installs its dependencies, including workspace packages, into that directory's `node_modules`. Select just one project with `--filter`, and leave out the `devDependencies` that production does not need with `--prod`.

```console
$ pnpm --filter @acme/cli --prod deploy ~/deploy/cli
? Verifying lockfile at ../deploy/cli/pnpm-lock.yaml against supply-chain policies (0/4 entries)...
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             ../deploy/cli/node_modules/.pnpm
✓ Lockfile at ../deploy/cli/pnpm-lock.yaml passes supply-chain policies (4/4 entries in 54ms)
../deploy/cli                            | Progress: resolved 4, reused 2, downloaded 0, added 4, done
Done in 68ms using pnpm v12.23.0
$ ls -A ~/deploy/cli
index.js
node_modules
package.json
pnpm-lock.yaml
pnpm-workspace.yaml
$ ls ~/deploy/cli/node_modules ~/deploy/cli/node_modules/@acme
/home/alice/deploy/cli/node_modules:
@acme
debug

/home/alice/deploy/cli/node_modules/@acme:
greet
logger
$ cd ~/deploy/cli && node index.js bob
[acme] hello, bob
```

The workspace's `@acme/greet` and `@acme/logger` go into `node_modules` not as symlinks but as packages whose files were copied. The extracted directory works even when it is cut off from the workspace.

The destination must be an empty directory. To overwrite a directory that has contents, add `--force`. For a project that needs a build, build it in the workspace first and then extract it.

**If you run `pnpm install` again inside the extracted directory, it goes looking for the original workspace packages.** This is because the extracted `package.json` writes the workspace dependencies with the absolute path of the original location, as in `"@acme/greet@file:///home/alice/acme/packages/greet"`. If you try it where the original workspace does not exist, the installation fails.

```console
$ pnpm install --frozen-lockfile
? Verifying lockfile against supply-chain policies (0/4 entries)...
✓ Lockfile passes supply-chain policies (4/4 entries in 56ms)
Lockfile is up to date, resolution step is skipped
Error: ERR_PNPM_FS_PACKLIST_IO

  × installing dependencies
  ╰─▶ I/O error while computing packlist for /home/alice/acme/packages/logger: No such file or directory (os error 2)
```

Treat the extracted directory as something you carry together with its `node_modules`. [Building a Docker image](../recipes/docker.md) explains how to use it when building a Docker image.
