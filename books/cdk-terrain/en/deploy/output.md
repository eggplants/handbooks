# `--outputs-file` / `cdktn output`: read outputs

After you apply, you may want to read a stack's output values from a script or another tool. `cdktn output` shows the output values saved in the state.

## `cdktn output`: show output values

When there is more than one stack, pass a name.

```console
$ cd ~/multi
$ cdktn output base
base
  config_path = base.conf
  cross-stack-output-local_filebase-conffilename = <sensitive>
  region_value = <sensitive>
```

An output marked `sensitive`, and an output that `cdktn` created for a reference between stacks (a name that starts with `cross-stack-output-`), show the value as `<sensitive>`. `cdktn output` reads the values from the applied state, so run `cdktn deploy` first.

## `--outputs-file`: write a JSON file

If you pass a file name to `--outputs-file`, it writes the output values as JSON. It works with `cdktn deploy` as well as `cdktn output`.

```console
$ cdktn output base --outputs-file outputs.json
The outputs have been written to /home/alice/multi/outputs.json
$ cat outputs.json
{
  "base": {
    "config_path": "base.conf"
  }
}
```

The JSON uses the stack names as keys, and the output names and values are listed under each. `sensitive` outputs are not written to the file. To write their values, add `--outputs-file-include-sensitive-outputs`.

```console
$ cdktn output base --outputs-file outputs-all.json --outputs-file-include-sensitive-outputs
The outputs have been written to /home/alice/multi/outputs-all.json
$ cat outputs-all.json
{
  "base": {
    "config_path": "base.conf",
    "cross-stack-output-local_filebase-conffilename": "base.conf",
    "region_value": "us-east-1"
  }
}
```

This produces a file that contains secret values, so take care where you put it and do not commit it to a repository.

You can also set it with an environment variable.

```console
$ CDKTF_OUTPUTS_FILE=outputs-env.json cdktn output base
The outputs have been written to /home/alice/multi/outputs-env.json
```

## Options

| Option | Contents |
|---|---|
| `--outputs-file` | The JSON file to write output values to. Works with `cdktn output` and `cdktn deploy` |
| `--outputs-file-include-sensitive-outputs` | Includes `sensitive` outputs in the file as well |
| `--skip-synth` | Makes `cdktn output` skip synthesis |
| `--skip-provider-lock` | Makes `cdktn output` not run `providers lock` |
| `-a`, `--app`, `-o`, `--output` | The same as for `cdktn synth` |

`cdktn output` also has the alias `outputs`.
