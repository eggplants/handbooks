# Global packages

Install a command-line tool that you want to use in any directory globally rather than in a project. Add `-g` (`--global`) to `pnpm add`.

```console
$ pnpm add -g cowsay
.../global/v11/23c3a-18ed7af2390142ad-0  | Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .local/share/pnpm/store/v11/links
.../global/v11/23c3a-18ed7af2390142ad-0  | Progress: resolved 33, reused 33, downloaded 0, added 33, done

dependencies:
+ cowsay 1.6.0

Done in 31ms using pnpm v12.23.0
$ cowsay -f tux hi
 ____
< hi >
 ----
   \
    \
        .--.
       |o_o |
       |:_/ |
      //   \ \
     (|     | )
    /'\_   _/`\
    \___)=(___/

```

The command is placed in `PNPM_HOME/bin`. If `pnpm setup` ([Installing `pnpm`](intro/install.md)) has put this directory on your PATH, you can use it right away. `pnpm bin -g` shows where it is.

```console
$ pnpm bin -g
/home/alice/.local/share/pnpm/bin
```

Do not run it with `sudo`. pnpm puts global packages in the home directory of the user who runs the command, so a command that changes the globals fails when you run it with `sudo`.

## Listing and removing

```console
$ pnpm list -g
Legend: production dependency, optional only, dev only

/home/alice/.local/share/pnpm/global/v11 (PRIVATE)
│
│   dependencies:
├── cowsay@1.6.0
├── node@24.22.3
└── pnpm@12.23.0
$ pnpm remove -g cowsay
Done in 2ms using pnpm v12.23.0
```

The `pnpm` in the list is pnpm itself, installed by `pnpm setup` or `pnpm self-update`, and `node` is the Node.js installed with `pnpm runtime set node -g` ([`devEngines.runtime`: pin the Node.js version](versions/runtime.md)).

| Command | Description |
|---|---|
| `pnpm add -g <pkg>` | Installs globally |
| `pnpm remove -g <pkg>` | Removes from the globals |
| `pnpm update -g [<pkg>]` | Updates global packages |
| `pnpm outdated -g` | Finds global packages that have newer versions |
| `pnpm list -g` | Lists global packages |
| `pnpm approve-builds -g` | Allows the build scripts of global packages |

## Each package is installed separately

Each global package is installed as a separate project under `PNPM_HOME/global/v11`. Each has its own `package.json` and lockfile, so installing one tool never changes the versions of another tool's dependencies.

Even if you list several packages separated by spaces, as in `pnpm add -g eslint prettier`, they are installed separately. To install packages together in a single `node_modules`, such as a plugin with a peer dependency and the package it plugs into, join them with `,`.

```console
$ pnpm add -g eslint,eslint-plugin-acme
```

Packages installed joined with `,` form a single set, and removing any one of them with `pnpm remove -g` removes the whole set.

## Build scripts and safety settings

Build script permissions and `minimumReleaseAge` also apply to globally installed packages. Global permissions are recorded not in the project's `pnpm-workspace.yaml` but in `globalPackagesConfig` in the global `config.yaml`. Allow them by adding `--allow-build` to `pnpm add -g`, or by running `pnpm approve-builds -g` afterwards.

For a tool you use only once, you can also run it with `pnx` without installing it globally ([`pnx`: run a package once without installing it](run/pnx.md)).
