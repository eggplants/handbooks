# Configuration file

You run `rg` with the same options every time. The chores of forgetting to add `--smart-case`, or of adding `-M` to omit long lines, shrink if you write the options in a configuration file. A shell alias can do the same thing, but an alias does not take effect for an `rg` called from inside a script or from another shell.

The configuration file of `rg` is a text file with one command-line option per line. `rg` does not go looking for a configuration file in a fixed place. If you put the path of the configuration file in the environment variable `RIPGREP_CONFIG_PATH`, it reads that file.

![The lines of the configuration file are added before the options on the command line. The one written later takes precedence](../images/config-prepend.svg)

The lines of the configuration file that is read are placed before the options you wrote on the command line. When options with the same meaning overlap, the one written later takes precedence, so what you specify on the command line overrides the contents of the configuration file on the spot.
