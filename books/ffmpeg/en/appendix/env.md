# Environment variables

`ffmpeg` has no configuration file. Its behavior is determined by command-line options, and environment variables come into play in few situations. This page lists the environment variables read by the FFmpeg 9.1 command-line tools, by purpose.

| Variable | Meaning |
|---|---|
| `FFREPORT` | If set, keeps the log in a file, as if `-report` had been given |
| `AV_LOG_FORCE_NOCOLOR` | If set, no color is applied to the log |
| `AV_LOG_FORCE_COLOR` | If set, color is applied to the log even when the output is not a terminal |
| `FFMPEG_DATADIR` | The directory where preset files read with `-pre` are looked for |
| `http_proxy` | The proxy used when reading input over HTTP |
| `no_proxy` | A list of hosts for which the proxy is not used |

## `FFREPORT`: keep the log in a file

If you set `FFREPORT` to some value and run the command, a log file is created in the current directory, just as with `-report`. You can capture a log without changing the command line, so it is useful when investigating an `ffmpeg` that another program calls internally.

If you write the value in the form `file=filename:level=number`, you can specify the file name and the log level.

```console
$ FFREPORT=file=report.log:level=32 ffmpeg -v error -i input.mp4 -c copy output.mkv
$ head -5 report.log
ffmpeg started on 2026-12-03 at 14:32:52
Report written to "report.log"
Log level: 32
Command line:
ffmpeg -v error -i input.mp4 -c copy output.mkv
```

Write `level` as a number. `32` corresponds to `info` and `48` to `debug`. If you do not specify it, it is `debug`. In `file`, `%p` is replaced with the name of the program and `%t` with the date and time.

## Turn color on and off

Only when the output is a terminal does `ffmpeg` display errors in red and warnings in yellow. If you send the log to a file or a pipe, there is no color. If you set `AV_LOG_FORCE_NOCOLOR`, there is no color even on a terminal. Conversely, if you set `AV_LOG_FORCE_COLOR`, color is applied even when the output is not a terminal.

```console
$ AV_LOG_FORCE_NOCOLOR=1 ffmpeg -i input.mp4 output.mkv
```

Either variable can have any value. Only whether it is set is checked.

## Exit codes

It is not an environment variable, but it is needed when you call `ffmpeg` from a script, so it is covered here. `ffmpeg` returns 0 on success and a nonzero value on failure.

```console
$ ffmpeg -v error -i input.mp4 -t 1 -y ok.mp4; echo "exit=$?"
exit=0
$ ffmpeg -v error -i missing.mp4 out.mp4; echo "exit=$?"
[in#0 @ 0x5b5af7ff7940] Error opening input: No such file or directory
Error opening input file missing.mp4.
Error opening input files: No such file or directory
exit=254
```

The nonzero value varies with the kind of failure, but the meanings of the values are not documented. In a script, look only at whether it is 0.

When you stop it partway with `Ctrl+C`, `ffmpeg` closes the output written so far properly and then exits with exit code 255. A file that plays as a partial video is left behind, so you cannot tell whether the conversion ran to the end from whether the output file exists. Decide by the exit code.
