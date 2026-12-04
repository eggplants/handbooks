# `pnx`: run a package once without installing it

You do not want to add a dependency for a command that scaffolds a project or for a tool you only want to try once. `pnx` fetches a package from the registry, installs it in a temporary location, and runs its command. It corresponds to npm's `npx`, and `pnpm dlx` and `pnpx` are the same thing.

```console
$ pnx cowsay "hello from pnx"
.../mx6apsms-2til                        | Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .cache/pnpm/dlx/4aa7d720bdba50d7b54cce224a27eebf/mx6apsms-2til/node_modules/.pnpm
.../mx6apsms-2til                        | Progress: resolved 33, reused 32, downloaded 1, added 33, done

dependencies:
+ cowsay 1.6.0

 ________________
< hello from pnx >
 ----------------
        \   ^__^
         \  (oo)\_______
            (__)\       )\/\
                ||----w |
                ||     ||
Done in 151ms using pnpm v12.23.0
```

The package goes under `~/.cache/pnpm/dlx`, and its files are linked from the store. Nothing is written to the project's `package.json` or `node_modules`. If you run the same command again right away, it skips the installation and starts immediately.

```console
$ pnx cowsay "again"
 _______
< again >
 -------
        \   ^__^
         \  (oo)\_______
            (__)\       )\/\
                ||----w |
                ||     ||
Done in 52ms using pnpm v12.23.0
```

What `pnx` installed is reused for 1 day (the default of `dlxCacheMaxAge` is 1440 minutes), and after that it is installed again on the next run.

## Choosing the version and the command

You can add a version or tag after the package name with `@` (`pnx create-vue@latest my-app`). When the package name and the command name differ, or when the package has several commands, name the package with `--package` and follow it with the command name.

```console
$ pnx --package=typescript tsc --version
.../mx6aq10u-2tq6                        | Progress: resolved 0, reused 0, downloaded 1, added 0
Downloading @typescript/typescript-linux-x64@7.0.2: 0.00 B/9.66 MB
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .cache/pnpm/dlx/d1e9c58664ada1a526495bef4fd156e4/mx6aq10u-2tq6/node_modules/.pnpm
.../mx6aq10u-2tq6                        | Progress: resolved 2, reused 0, downloaded 2, added 2, done

dependencies:
+ typescript 7.0.2

Version 7.0.2
Done in 806ms using pnpm v12.23.0
```

## Build scripts and safety settings

The build scripts of the package that you run with `pnx` itself run by default. For the build scripts of its dependencies, pnpm asks whether to run them if you are on a terminal, and does not run them otherwise. To allow a dependency's build in advance, pass its name to `--allow-build`.

```console
$ pnx --allow-build=esbuild acme-bundler build
```

`pnx` follows the `minimumReleaseAge` and `trustPolicy` of the project in the current directory. As with `pnpm install`, it does not choose versions that were just published ([Protecting yourself from dependencies](../security/README.md)). It does not, however, use the project's `overrides`, `patchedDependencies`, and similar settings.

## Running package managers and Node.js

If you pass a name such as `node`, `npm`, `yarn`, or `bun` to `pnx`, it installs and runs that tool itself rather than the npm package of the same name. `pnx node@22 --version` runs Node.js 22, and `pnx yarn@4 install` runs Yarn 4.
