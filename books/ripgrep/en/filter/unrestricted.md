# `-u`: remove the filters step by step

When the line you are looking for does not turn up, the cause may be that its file was left out of the search. `-u` (`--unrestricted`) removes the automatic filtering as many times as you repeat it.

| Option | Filtering removed | Equivalent options |
|---|---|---|
| `-u` | Ignore files | `--no-ignore` |
| `-uu` | Also hidden files | `--no-ignore --hidden` |
| `-uuu` | Also the binary check | `--no-ignore --hidden --binary` |

`.env` has a line that contains `SECRET`, but it is listed in `.gitignore`, and it is also a hidden file.

```console
$ rg SECRET; echo "exit=$?"
exit=1
$ rg -u SECRET; echo "exit=$?"
exit=1
$ rg -uu SECRET
.env
1:SECRET_KEY=not-a-real-secret
```

`-u` only removes the ignore files, so `.env` stays left out as a hidden file and is not found. With `-uu`, hidden files also become targets, and it was found.

## `-uu` also searches inside `.git`

When you make hidden files targets, the inside of the `.git` directory is searched too. Even the sample files in `.git/hooks/` end up in the results.

```console
$ rg -uu -c TODO
.git/hooks/sendemail-validate.sample:4
README.md:1
src/acme/config.py:1
src/acme/server.py:1
bin/acme-deploy:1
web/app.js:1
```

If you want to leave out only `.git`, add `-g '!.git'` ([`-g` / `-G` / `--iglob`: filter with globs](glob.md)).

## `-uuu` also searches binary files

`-uuu` includes `--binary`. `--binary` searches binary files but does not show the matching lines ([`--binary` / `-a`: handle binary files](../encoding/binary.md)).

```console
$ rg -uuu -c alpha assets
assets/blob.dat:1
```

If a search with `-u` gave more results, the extra ones had been left out automatically. To find out which filter left them out, use `--debug` ([`--debug`: find out why a file was excluded](debug.md)).
