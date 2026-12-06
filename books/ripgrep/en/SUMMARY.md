# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `rg` is](intro/what-is-ripgrep.md)
  - [Operating environment](intro/requirements.md)
  - [Installing `rg`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`rg PATTERN`: search the current directory](basics/search.md)
  - [Where to search: files, directories, and standard input](basics/paths.md)
  - [The output format differs between a terminal and a pipe](basics/output-format.md)
  - [Exit status](basics/exit-status.md)

## Part 2: Searching

- [Patterns](pattern/README.md)
  - [`-e` / `-f`: pass multiple patterns](pattern/multiple.md)
  - [`-F`: search for a literal string](pattern/fixed-strings.md)
  - [`-i` / `-S` / `-s`: choose how letter case is handled](pattern/case.md)
  - [`-w` / `-x` / `-v`: change the match condition](pattern/match-conditions.md)
  - [Regular expression syntax](pattern/regex.md)
  - [Unicode and searching Japanese text](pattern/unicode.md)
  - [`-U`: search across multiple lines](pattern/multiline.md)
  - [`-P`: use lookahead and backreferences](pattern/pcre2.md)
- [Narrowing the search targets](filter/README.md)
  - [Automatic filtering](filter/automatic.md)
  - [`.gitignore` / `.ignore` / `.rgignore`: ignore file precedence](filter/ignore-files.md)
  - [`-u`: remove the filters step by step](filter/unrestricted.md)
  - [`-g` / `-G` / `--iglob`: filter with globs](filter/glob.md)
  - [`-t` / `-T`: filter by file type](filter/type.md)
  - [`--type-add` / `--type-clear`: define file types](filter/type-define.md)
  - [`-.` / `-L` / `-d` / `--max-filesize`: adjust how far the walk goes](filter/walk.md)
  - [`--files` / `--in`: work with the list of search targets](filter/files.md)
  - [`--debug`: find out why a file was excluded](filter/debug.md)
- [Showing results](output/README.md)
  - [`-A` / `-B` / `-C`: show the lines before and after](output/context.md)
  - [`-o` / `-r`: extract and replace the matched part](output/replace.md)
  - [`--heading` / `--column` / `--vimgrep` / `-p`: change the output layout](output/layout.md)
  - [`-c` / `-l` / `--files-without-match` / `-q`: print only counts and whether there is a match](output/summary.md)
  - [`--json`: output results as JSON Lines](output/json.md)
  - [`--color` / `--colors`: set colors](output/color.md)
  - [`--sort` / `--sortr`: set the sort order](output/sort.md)
  - [`--hyperlink-format`: turn paths into hyperlinks](output/hyperlink.md)
  - [`-M` / `-m` / `--trim` / `--stats`: limit the amount of output](output/limits.md)
- [Character encodings and binary files](encoding/README.md)
  - [`-E`: search encodings other than UTF-8](encoding/encoding.md)
  - [`--binary` / `-a`: handle binary files](encoding/binary.md)
  - [`--crlf` / `--null-data`: change the line terminator](encoding/line-terminator.md)
- [Preprocessing before the search](preprocess/README.md)
  - [`-z`: search compressed files](preprocess/search-zip.md)
  - [`--pre` / `--pre-glob`: preprocess files with any command](preprocess/pre.md)

## Part 3: Configuration and operation

- [Configuration file](config/README.md)
  - [`RIPGREP_CONFIG_PATH`: load a configuration file](config/rc-file.md)
  - [Precedence of the configuration file and the command line](config/precedence.md)
- [Speed and resources](performance/README.md)
  - [Why `rg` is fast](performance/why-fast.md)
  - [`-j` / `RIPGREP_THREADS`: set the number of threads](performance/threads.md)
  - [`--mmap` / `--regex-size-limit` / `--dfa-size-limit`: tune memory use](performance/limits.md)
  - [How PCRE2 changes the speed](performance/pcre2-speed.md)
- [Shell integration](shell/README.md)
  - [`--generate`: generate completions and man pages](shell/completion.md)
  - [When `rg` is a different command](shell/alias.md)

## Part 4: Recipes

- [Recipes](recipes/README.md)
  - [Replace in bulk with `xargs` and `sed`](recipes/replace-files.md)
  - [Pass results to an editor with `--vimgrep`](recipes/vimgrep.md)
  - [Aggregate with `--json` and `jq`](recipes/json-jq.md)
  - [Moving from `grep` / `git grep`](recipes/from-grep.md)
  - [What to check when there are no results](recipes/no-results.md)

## Appendix

- [Option reference](appendix/options.md)
- [Environment variables](appendix/environment.md)
- [Exit status](appendix/exit-status.md)
- [Deprecated options](appendix/deprecated.md)
