# `pnpm list` / `pnpm why`: see what is installed and why

`pnpm list` (alias `ls`) shows the project's direct dependencies.

```console
$ pnpm list
Legend: production dependency, optional only, dev only

hello@1.0.0 /home/alice/hello
│
│   dependencies:
├── chalk@4.1.0
├── debug@4.4.3
│
│   devDependencies:
└── prettier@3.10.1

3 packages
```

`--depth` decides how many levels down to show. `--depth 1` also shows the dependencies of the direct dependencies.

```console
$ pnpm list --depth 1
Legend: production dependency, optional only, dev only

hello@1.0.0 /home/alice/hello
│
│   dependencies:
├─┬ chalk@4.1.0
│ ├── ansi-styles@4.3.0
│ └── supports-color@7.2.0
├─┬ debug@4.4.3
│ ├── ms@2.1.3
│ └── supports-color@7.2.0 peer
│
│   devDependencies:
└── prettier@3.10.1

7 packages
```

The `peer` next to `supports-color` under `debug` shows that `debug` asks for it as a peer dependency and that the one `chalk` brought in was used for it. To show every level, use `--depth Infinity`.

| Option | Description |
|---|---|
| `--depth <number>` | How many levels down to show. The default is `0` (direct dependencies only) |
| `--prod`, `-P` | Only `dependencies` and `optionalDependencies` |
| `--dev`, `-D` | Only `devDependencies` |
| `--long` | Also shows the description, the repository, and the location (`pnpm ll` does the same) |
| `--json` | Prints JSON |
| `--parseable` | Prints one package directory per line |
| `--global`, `-g` | Lists the globally installed packages |

`--parseable` is suited to passing the output to other commands. It also tells you where each package is in the virtual store.

```console
$ pnpm list --parseable
/home/alice/hello
/home/alice/hello/node_modules/.pnpm/chalk@4.1.0/node_modules/chalk
/home/alice/hello/node_modules/.pnpm/debug@4.4.3_supports-color@7.2.0/node_modules/debug
/home/alice/hello/node_modules/.pnpm/prettier@3.10.1/node_modules/prettier
```

The directory name of `debug` has `_supports-color@7.2.0` appended because pnpm creates a separate directory for each resolution of the peer dependencies.

## `pnpm why`: find out why a package is installed

If `node_modules` contains a package you do not remember listing in `package.json`, pass its name to `pnpm why`. It prints the path that leads from that package up through its dependents to the project.

```console
$ pnpm why has-flag
has-flag@4.0.0
└─┬ supports-color@7.2.0
  ├─┬ chalk@4.1.0
  │ └── hello@1.0.0 (dependencies)
  └─┬ debug@4.4.3
    └── hello@1.0.0 (dependencies)

Found 1 version of has-flag
```

`has-flag` is a dependency of `supports-color`, and `supports-color` is used by both `chalk` and `debug`. From this tree you can tell that `has-flag` will not disappear even if you remove `chalk`. If you check again after actually running `pnpm remove chalk`, only the path through `debug` remains.

```console
$ pnpm why has-flag
has-flag@4.0.0
└─┬ supports-color@7.2.0
  └─┬ debug@4.4.3
    └── hello@1.0.0 (dependencies)

Found 1 version of has-flag
```

Names can also be patterns that use `*`.

```console
$ pnpm why "color-*"
color-convert@2.0.1
└─┬ ansi-styles@4.3.0
  └─┬ chalk@4.1.0
    └── hello@1.0.0 (dependencies)

color-name@1.1.4
└─┬ color-convert@2.0.1
  └─┬ ansi-styles@4.3.0
    └─┬ chalk@4.1.0
      └── hello@1.0.0 (dependencies)

Found 1 version of color-convert
Found 1 version of color-name
```

If several versions of the same package are installed, a tree is printed for each version. In the following example, `ms-legacy@npm:ms@2.0.0` was added so that `ms` is installed in two versions.

```console
$ pnpm why ms
ms@2.0.0
└── hello@1.0.0 (dependencies)

ms@2.1.3
└─┬ debug@4.4.3
  └── hello@1.0.0 (dependencies)

Found 2 versions of ms
```

Use `pnpm why` also when you want to find out which dependency a package with a reported vulnerability comes from ([`pnpm audit`: find vulnerable dependencies](audit.md)).
