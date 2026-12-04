# Configuration files and environment variables

This page collects the files and environment variables that yt-dlp reads, by location. The syntax and priority of configuration files were explained in [Configuration files](../config/README.md).

## Configuration files

Those higher in the table take priority. Command-line options take priority over every configuration file.

| Kind | Location |
|---|---|
| Specified file | The file passed with `--config-locations`. If you pass a directory, the `yt-dlp.conf` in it |
| Portable | `yt-dlp.conf` in the same directory as the executable. When running from source, the parent directory of `yt_dlp` |
| Home | `yt-dlp.conf` in the destination specified with `-P`; the current directory if there is no `-P` |
| User | The first one found among the candidates in the table below |
| System | The first one found among `/etc/yt-dlp.conf`, `/etc/yt-dlp/config`, and `/etc/yt-dlp/config.txt` |

The candidates for the user configuration file are searched for in this order.

| Order | Location |
|---|---|
| 1 | `${XDG_CONFIG_HOME}/yt-dlp.conf` |
| 2 | `${XDG_CONFIG_HOME}/yt-dlp/config` |
| 3 | `${XDG_CONFIG_HOME}/yt-dlp/config.txt` |
| 4 | `${APPDATA}/yt-dlp.conf` |
| 5 | `${APPDATA}/yt-dlp/config` |
| 6 | `${APPDATA}/yt-dlp/config.txt` |
| 7 | `~/yt-dlp.conf` |
| 8 | `~/yt-dlp.conf.txt` |
| 9 | `~/.yt-dlp/config` |
| 10 | `~/.yt-dlp/config.txt` |

Number 2 is recommended on Linux and macOS, and number 5 on Windows. Numbers 4 to 6 are searched for only when `APPDATA` is set.

## Other files and directories

| Location | Contents | Option that changes it |
|---|---|---|
| `${XDG_CACHE_HOME}/yt-dlp` | The cache | `--cache-dir`, `--no-cache-dir` |
| `~/.netrc` | Usernames and passwords. Read only when `--netrc` is given | `--netrc-location` |
| `${XDG_CONFIG_HOME}/yt-dlp/plugins/` | Plugins | `--plugin-dirs`, `--no-plugin-dirs` |
| `${XDG_CONFIG_HOME}/yt-dlp-plugins/` | Plugins | Same as above |
| `~/.yt-dlp/plugins/`, `~/yt-dlp-plugins/` | Plugins | Same as above |
| `/etc/yt-dlp/plugins/`, `/etc/yt-dlp-plugins/` | System plugins | Same as above |

On Windows, plugins are also read from `${APPDATA}/yt-dlp/plugins/` and `${APPDATA}/yt-dlp-plugins/`. The `yt-dlp-plugins/` directory next to the executable is also included.

## Environment variables

| Variable | When not set | Meaning |
|---|---|---|
| `XDG_CONFIG_HOME` | `~/.config` | The directory searched for configuration files and plugins |
| `XDG_CACHE_HOME` | `~/.cache` | The directory where the cache is placed |
| `APPDATA` | | On Windows, the directory searched for configuration files and plugins |
| `HOME` | | Where `~` points. On Windows, `USERPROFILE` is used if it is not set |
| `PATH` | | Where ffmpeg, JavaScript runtimes, and external downloaders are searched for |
| `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY` | | Proxies. Not used when `--proxy` is given |
| `NO_PROXY` | | Hosts that bypass the proxy |
| `NO_COLOR` | | If it has a value, the output is not colored |
| `YTDLP_NO_PLUGINS` | | If it has a value, plugins are not loaded |
| `YTDLP_NO_LAZY_EXTRACTORS` | | If it has a value, lazy loading of extractors is not used. For developers |
| `SSLKEYLOGFILE` | | The file to which TLS keys are written. Used for analyzing traffic |

Inside the values of options that take paths (such as `-o`, `-P`, and `--config-locations`), `~` and `${VARIABLE}` are expanded. On Windows, the `${VARIABLE}` form works as well as `%VARIABLE%`.

## What to put in a configuration file and what not to

Whatever you write in a configuration file applies to every run.

Useful things to put there.

- The destination and file name (`-P`, `-o`)
- An upper limit on quality (`-S res:1080`)
- Subtitle languages (`--sub-langs`)
- The JavaScript runtime (`--js-runtimes`)
- `--no-playlist`, so that you do not download a whole playlist by accident
- Your own aliases (`--alias`)

Things better left out.

- `--cookies-from-browser`. It makes every run logged in and raises the risk of the account being restricted
- Client specifications with `--extractor-args`. Even if an update to yt-dlp improves the defaults, the old specification stays
- `--impersonate`. It can slow down all traffic
- Options you want to vary by purpose, such as `-x` and `-f`. Make them aliases, or put them in a separate configuration file and have `--config-locations` read it
