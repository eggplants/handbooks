# `--netrc` / `-u`: log in with a username and password

For some sites, yt-dlp's extractor implements the login procedure. For such sites, you can log in by passing a username and password, without preparing cookies. This is convenient when you run yt-dlp in an environment with no browser.

Which sites support this method differs from extractor to extractor. YouTube does not. If you pass a username and password, the following warning appears and processing continues without logging in.

```text
WARNING: [youtube] Login with password is not supported for YouTube. Use --cookies-from-browser or --cookies for the authentication. See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp  for how to manually pass cookies. Also see  https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies  for tips on effectively exporting YouTube cookies
```

## `-u` / `-p`: pass them on the command line

Pass the username and password with `-u` (`--username`) and `-p` (`--password`).

```console
$ yt-dlp -u alice@example.com -p 'password' URL
```

If you leave out `-p`, yt-dlp asks for the password interactively. The characters you type are not displayed. Pass a two-factor authentication code with `-2` (`--twofactor`).

A password written on the command line stays in the shell history and is visible to other users in the process list while the command runs. yt-dlp itself hides these values in the `-v` log.

```console
$ yt-dlp -v -u alice@example.com -p hunter2 -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -1
[debug] Command-line config: ['-v', '-u', 'PRIVATE', '-p', 'PRIVATE', '-s', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
```

If you paste `-v` output into a bug report, the username and password do not leak. The values hidden are those of `-u`, `-p`, `--video-password`, `--ap-username`, and `--ap-password`.

## `--netrc`: write them in a file

To avoid typing the password every time, write it in a file called `.netrc`. `.netrc` is a file that FTP clients and similar programs have long used to hold a username and password for each host.

```console
$ touch ~/.netrc
$ chmod 600 ~/.netrc
```

Restrict the permissions to yourself so that other users cannot read it. In the contents, write one site per line.

```text
machine twitch login alice password YOUR_PASSWORD
machine vimeo login alice@example.com password YOUR_PASSWORD
```

What follows `machine` is not a host name but the name of an extractor, written in lowercase. You can look up extractor names with `--list-extractors`.

`.netrc` is read only when you give `-n` (`--netrc`).

```console
$ yt-dlp -n URL
```

If you write `--netrc` in the configuration file, yt-dlp logs in automatically on the sites that support it. When you put `.netrc` somewhere other than `~`, specify the file or directory with `--netrc-location`.

## `--netrc-cmd`: get the password from a command

`.netrc` keeps the password on disk in plain text. To avoid that, specify a command that outputs the password with `--netrc-cmd`.

```console
$ yt-dlp --netrc-cmd 'gpg --decrypt ~/.authinfo.gpg' URL
```

The command should write text in the same format as `.netrc` to standard output and exit with 0 on success. A `{}` inside the command is replaced with the extractor's name. You can use this to query a password manager's command-line tool for the entry for each site.

## Per-video passwords

Sometimes the password protects the video itself rather than an account, as with Vimeo's restricted videos. Pass this password with `--video-password`.

```console
$ yt-dlp --video-password 'password' URL
```

## Client certificates

For a site that requires a client certificate, such as a company's internal video server, pass a PEM-format certificate to `--client-certificate`. If the private key is in a separate file, specify it with `--client-certificate-key`, and if the key is encrypted, pass the password with `--client-certificate-password`.
