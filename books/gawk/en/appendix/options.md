# Options

These are the main options shown by `gawk --help`, arranged by the situation in which you use them. Short and long forms are listed together, separated by a comma.

## Passing the program

| Option | Description |
|---|---|
| `-f`, `--file` | Read the program from a file |
| `-e`, `--source` | Pass the program as an argument |
| `-E`, `--exec` | Same as `-f`. Does not read later arguments as options and does not allow `var=value` assignments |
| `-i`, `--include` | Load an `awk` library or an extension (for example `-i inplace`) |
| `-l`, `--load` | Load an extension library |
| `-v`, `--assign` | Assign a value to a variable before `BEGIN` |
| `-F`, `--field-separator` | Set `FS` |

## How input is read

| Option | Description |
|---|---|
| `-k`, `--csv` | Read by the rules of CSV |
| `-b`, `--characters-as-bytes` | Treat each byte of input and output as one character |
| `-n`, `--non-decimal-data` | Interpret hexadecimal and octal numbers in input data |
| `-N`, `--use-lc-numeric` | Use the locale's decimal point when reading numbers from input |
| `-M`, `--bignum` | Calculate with arbitrary precision |

## Restrictions and compatibility

| Option | Description |
|---|---|
| `-S`, `--sandbox` | Forbid `system()`, redirection, loading of extensions, and so on |
| `-c`, `--traditional` | Compatibility mode. Disables gawk's extensions |
| `-P`, `--posix` | Follow the POSIX specification strictly |

## Inspecting programs

| Option | Description |
|---|---|
| `-L`, `--lint` | Warn about suspicious code. With `=fatal`, warnings become errors |
| `-p`, `--profile` | Output a copy of the program with execution counts |
| `-o`, `--pretty-print` | Output the program in formatted form. Does not run it |
| `-D`, `--debug` | Run under the debugger |
| `-d`, `--dump-variables` | At exit, write a list of global variables to a file |

## Showing information

| Option | Description |
|---|---|
| `-h`, `--help` | Show usage |
| `-V`, `--version` | Show the version |
| `--` | Do not read later arguments as gawk options |
