# Narrowing the search targets

The surest way to remove noise from search results is to search fewer files. `rg` narrows down the files in two stages before it searches.

The first stage happens while the directories are walked. Files that are listed in ignore files such as `.gitignore`, hidden files, files that do not meet the conditions given with `-g` or `-t`, files deeper than the depth set with `-d`, and files larger than `--max-filesize` drop out before they are opened. The second stage happens after a file is opened. A file in which a sign of binary content (a NUL byte) is found drops out of the search.

![While walking the directories, files pass through conditions such as ignore files and hidden files; after they are opened, they pass the binary check, and the files that remain are searched](../images/auto-filter.svg)

The handling of binary files in the second stage is explained together with character encodings in [Character encodings and binary files](../encoding/README.md). This chapter covers the first stage, that is, the options that decide which files to open.
