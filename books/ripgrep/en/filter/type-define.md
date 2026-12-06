# `--type-add` / `--type-clear`: define file types

When the types that come built in do not have the combination you want, define one yourself. Pass `NAME:GLOB` to `--type-add`, and a type with that name is available for that one run only.

```console
$ rg --type-add 'web:*.{html,css,js}' --files -tweb
vendor/lib.js
web/app.js
web/index.html
web/style.css
```

You can add globs as many times as you like. To give one type several globs, repeat `--type-add` or bundle them with `{}`.

```console
$ rg --type-add 'conf:*.toml' --type-add 'conf:Makefile' --files -t conf
Makefile
acme.toml
```

## `include:` bundles existing types

To bundle types that already exist, write `NAME:include:TYPE,TYPE`.

```console
$ rg --type-add 'src:include:py,js' --files -t src
vendor/lib.js
tests/test_tasks.py
tests/test_config.py
src/acme/__init__.py
src/acme/config.py
src/acme/server.py
src/acme/tasks.py
src/acme/utils.py
web/app.js
```

## Globs are applied to file names

The globs of a type are applied to the name of the file (the part without the directories). A glob that contains a path, such as `bin/*`, does not work. If you want to make the extensionless `acme-deploy` a type, write only the name.

```console
$ rg --type-add 'deploy:acme-deploy' --files -t deploy
bin/acme-deploy
```

When you want to narrow down by path, use `-g` rather than a type ([`-g` / `-G` / `--iglob`: filter with globs](glob.md)).

## `--type-clear`: empty the definition of a type

`--type-clear` removes all the globs from a type. If you use `--type-add` after removing them, you can replace the definition.

```console
$ rg --type-clear py --type-add 'py:*.py' --type-list | rg '^py:'
py: *.py
```

`*.pyi` dropped out of the `py` type.

## To keep a definition

`--type-add` takes effect only for that one command, and `rg` does not save type definitions anywhere. If you want to use one every time, make it a shell alias or write it in the configuration file ([`RIPGREP_CONFIG_PATH`: load a configuration file](../config/rc-file.md)).
