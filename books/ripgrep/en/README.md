# Introduction

You want to find every `TODO` in a repository. You run `grep -rn TODO .`, and along with the lines you were after, you get lines from the sample files in `.git/hooks/`.

```console
$ grep -rn TODO .
./web/app.js:11:// TODO: show the elapsed time of each task
./src/acme/server.py:28:    # TODO: shut down gracefully on SIGTERM
./src/acme/config.py:8:    # TODO: support the ACME_CONFIG environment variable
./bin/acme-deploy:7:# TODO: roll back on failure
./README.md:15:TODO: document the server mode.
./.git/hooks/sendemail-validate.sample:22:# Replace the TODO placeholders with appropriate checks according to your
./.git/hooks/sendemail-validate.sample:27:	# TODO: Replace with appropriate checks (e.g. spell checking).
./.git/hooks/sendemail-validate.sample:35:	# TODO: Replace with appropriate checks for this patch
./.git/hooks/sendemail-validate.sample:41:	# TODO: Replace with appropriate checks for the whole series
```

If there is a `node_modules/` or a build output directory, grep reads that too. To leave it out, you add `--exclude-dir` options one at a time, and soon the options are longer than the string you are looking for.

ripgrep (the command is `rg`) is a command for searching files managed by Git, such as source code. By default it walks the current directory recursively, and it skips files listed in `.gitignore`, hidden files, and binary files without being asked.

```console
$ rg TODO
README.md
15:TODO: document the server mode.

src/acme/config.py
8:    # TODO: support the ACME_CONFIG environment variable

src/acme/server.py
28:    # TODO: shut down gracefully on SIGTERM

bin/acme-deploy
7:# TODO: roll back on failure

web/app.js
11:// TODO: show the elapsed time of each task
```

![grep opens every file; ripgrep narrows the files down by the ignore rules and then opens them](images/before-after.svg)

Filtering does more than cut the noise in the results: it also reduces the number of files that get read. Combined with a design that walks directories and searches in parallel on multiple threads, it keeps you from waiting on a search even in a large repository.

## Audience

This book assumes you can run commands in a shell and have used `grep`. Knowing regular expressions helps, but [Regular expression syntax](pattern/regex.md) in Part 2 covers the essentials. You need some Git knowledge in the sections that deal with `.gitignore`.

## Version

The explanations and examples in this book are based on ripgrep 16.0.0, released on November 22, 2026. You can check your version with `rg --version`. The examples were run with the official Linux x86_64 binary (the musl build, with PCRE2).

```console
$ rg --version | head -1
ripgrep 16.0.0 (rev 669cb4c755)
```

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

Unless noted otherwise, the examples were run under `/home/alice/acme`. `acme` is a fictional Git repository for a small task runner written in Python, which runs the tasks you write in a configuration file. It was made for this book, and its contents are as follows.

```text
acme/
├── .env                 Not tracked by Git (listed in .gitignore)
├── .git/
├── .github/workflows/   CI configuration
├── .gitignore
├── Makefile
├── README.md
├── acme.toml            Task configuration
├── assets/              logo.png, blob.dat (binary)
├── bin/acme-deploy      Shell script with no extension
├── build/               Build output (listed in .gitignore)
├── data/                CSV files and compressed access logs
├── docs/                architecture.md, ja/guide.md, spec.pdf
├── legacy/              Files in Shift_JIS, EUC-JP, UTF-16, and CRLF
├── logs/app.log         Log file (listed in .gitignore)
├── node_modules/        (listed in .gitignore)
├── shared -> ../acme-shared   Symbolic link to the neighboring directory
├── src/acme/            Python source
├── tests/
├── vendor/lib.js        JavaScript with one long line
└── web/                 HTML, JavaScript, and CSS
```

The examples were run on a pseudo-terminal, so that the output has the same form as it does when you run the command in a terminal. `rg` changes its output depending on whether the output goes to a terminal, so the results look different when piped or redirected ([The output format differs between a terminal and a pipe](basics/output-format.md)).

`rg` searches multiple files in parallel, so the order of results that span several files can change from run to run. The results in this book come from a single run. [`--sort` / `--sortr`: set the sort order](output/sort.md) explains how to fix the order.

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 is all you need. In Part 2 you can look up what you need: the pattern to search for, narrowing the search targets, how results are shown, character encodings and binary files, and preprocessing before a search, in that order. Part 3 covers the configuration file, speed, and integration with the shell. Part 4 has worked examples that combine ripgrep with other commands. The appendix lists the options and environment variables.
