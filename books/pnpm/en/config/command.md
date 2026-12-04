# `pnpm config`: read and write settings

You can write the configuration files by hand, but if you use `pnpm config`, pnpm decides which file to write to and stops you if you try to write somewhere a setting cannot go.

## Reading a value

`pnpm config get <name>` shows the value that is in effect now. If you run it inside a project, the project's settings are reflected.

```console
$ pnpm config get minimumReleaseAge
10080
$ pnpm config get globalconfig
/home/alice/.config/pnpm/config.yaml
$ cat ~/.config/pnpm/config.yaml
minimumReleaseAge: 10080
updateNotifier: false
```

Passing `globalconfig` tells you where the global `config.yaml` is. `pnpm config list` shows all the settings in effect as JSON. Tokens and passwords are masked.

The name can also be a path joined with `.`, such as `allowBuilds.esbuild` or `catalog.debug`.

## Writing a value

`pnpm config set` writes to the global `config.yaml` by default. To write to the project's `pnpm-workspace.yaml`, add `--location=project`.

```console
$ pnpm config set --location=project minimumReleaseAge 2880
$ cat pnpm-workspace.yaml
minimumReleaseAge: 2880
$ pnpm config get minimumReleaseAge
2880
```

You can also pass the name in kebab-case, such as `save-exact`, and it is written to the file in camelCase.

```console
$ pnpm config set --global save-exact true
$ cat ~/.config/pnpm/config.yaml
minimumReleaseAge: 10080
saveExact: true
updateNotifier: false
```

If you try to write a project-only setting to the global config, it is an error.

```console
$ pnpm config set --global node-linker hoisted
Error: ERR_PNPM_CONFIG_SET_UNSUPPORTED_YAML_CONFIG_KEY

  × The key "node-linker" isn't supported by the global config.yaml file
  help: Try setting them instead to the local pnpm-workspace.yaml file
```

To write an array or an object, add `--json` and pass the value as JSON.

```console
$ pnpm config set --location=project --json allowBuilds '{"esbuild": true}'
```

`pnpm config delete <name>` deletes a setting. To delete a global setting, add `--global`.

## Short forms

`pnpm get` and `pnpm set` are short forms of `pnpm config get` and `pnpm config set`.

| Command | Description |
|---|---|
| `pnpm config get <name>` | Shows the value in effect now |
| `pnpm config get --global <name>` | Shows only the global value |
| `pnpm config set <name> <value>` | Writes to the global `config.yaml` |
| `pnpm config set --location=project <name> <value>` | Writes to the project's `pnpm-workspace.yaml` |
| `pnpm config delete <name>` | Deletes a setting |
| `pnpm config list` | Shows all settings as JSON |
