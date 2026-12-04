# The shape of `node_modules`

If you are used to npm, the first look inside a `node_modules` created by pnpm can be a surprise. The top level holds only the dependencies you listed in `package.json`, and every one of them is a symlink. So where is the `ms` that `debug` uses?

```console
$ ls -l node_modules | tail -n +2
lrwxrwxrwx 1 alice alice 36 Dec  3 00:30 debug -> .pnpm/debug@4.4.3/node_modules/debug
lrwxrwxrwx 1 alice alice 43 Dec  3 00:30 prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
```

The actual packages are under `node_modules/.pnpm`. pnpm calls this directory the virtual store. Each package sits at `<name>@<version>/node_modules/<name>`, and the packages it depends on appear next to it, in the same `node_modules`, as symlinks. Leaving out the files and drawing only the directories and links gives the following.

```text
node_modules
├── .bin
│   └── prettier
├── debug -> .pnpm/debug@4.4.3/node_modules/debug
├── prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
└── .pnpm
    ├── debug@4.4.3
    │   └── node_modules
    │       ├── debug
    │       └── ms -> ../../ms@2.1.3/node_modules/ms
    ├── ms@2.1.3
    │   └── node_modules
    │       └── ms
    ├── prettier@3.10.1
    │   └── node_modules
    │       └── prettier
    └── node_modules
        └── ms -> ../ms@2.1.3/node_modules/ms
```

When the code of `debug` loads `ms`, Node.js looks for `node_modules/ms` starting from where `debug` is located and moving up through the parent directories, and it finds the link at `.pnpm/debug@4.4.3/node_modules/ms`. The same happens when your project's code loads `debug`: it follows the link at `node_modules/debug` at the top level. Each package finds its own dependencies simply because Node.js resolves modules by its usual rules.

![Files in the store are hard-linked into the virtual store, and symlinks from the top level of node_modules point to them](../images/store-links.svg)

There are two kinds of links. The package files in the virtual store are hard links to files in the store, which exists once per machine ([The store and hard links](store.md)). Packages inside the virtual store, and the top level of `node_modules`, are connected by symlinks to directories. Because only the dependencies you declared appear at the top level, packages you did not declare cannot be imported from your project ([Undeclared dependencies cannot be imported](strict.md)).

No matter how deep the dependencies go, the virtual store stays the same depth. Even if `foo` depends on `bar` and `bar` depends on `qar`, all three sit side by side under `.pnpm` and are connected only by links.

For tools that do not cope with this layout, you can also create the same flat `node_modules` as npm does ([`nodeLinker`: use the same flat layout as `npm`](hoisted.md)).
