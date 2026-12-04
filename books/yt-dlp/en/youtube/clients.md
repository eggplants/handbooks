# `--extractor-args`: specify the client and PO Token

Some extractors have fine-grained settings that apply only to their own site. These settings are too specific to be general options, so you pass them through `--extractor-args`. The YouTube extractor has the most of these settings, and many workarounds for failed downloads are found here.

The settings described here change frequently as YouTube changes. While the default behavior works, leave them alone. Even when an update to yt-dlp improves the defaults, an old specification left in the configuration file keeps you from benefiting.

## Syntax

Write the value in the form `EXTRACTOR:ARGUMENT=VALUE`.

```console
$ yt-dlp --extractor-args 'youtube:player_client=android_vr' URL
```

Separate multiple values for one argument with `,`, and separate multiple arguments with `;`. `;` is a special character for the shell, so put the whole thing in quotes.

```console
$ yt-dlp --extractor-args 'youtube:player_client=tv,mweb;skip=hls' URL
```

To pass arguments for another extractor, write `--extractor-args` again. You can write `-` in place of `_` in an argument name.

## YouTube clients

YouTube has several official clients: browsers, smartphone apps, TV apps, and so on. yt-dlp pretends to be one of them when it requests information about a video. Each client gets back a different set of formats and is asked to meet different conditions.

The next two lines, which appeared in the log of the first example, show that the information was obtained as two clients, `tv_samsung` and `visionos`.

```text
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
```

By default, three are used, `tv_samsung`, `visionos`, and `web`, and the formats obtained from them together make up the `-F` list. When there is no JavaScript runtime, `tv_samsung` and `web` drop out. When you are logged in with cookies, a different combination is used.

You can specify which clients to use with `player_client`.

```console
$ yt-dlp --extractor-args 'youtube:player_client=android_vr' -O '%(formats.:.format_id)l' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
WARNING: [youtube] SkVqJ1SGeL0: android_vr client https formats require a GVS PO Token which was not provided. They will be skipped as they may yield HTTP Error 403. You can manually pass a GVS PO Token for this client with --extractor-args "youtube:po_token=android_vr.gvs+XXX". For more information, refer to  https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide
sb3, sb2, sb1, sb0, 18
```

With only `android_vr`, the only format left to choose from is the 360p `18`. The rest were removed because the PO Token mentioned in the warning was missing. The default clients are chosen because, on today's YouTube, they are the combination that gets the most formats without extra preparation.

`default` stands for the default clients, and putting `-` in front removes one. `player_client=default,-web` removes `web` from the default. To add one to the default, write `player_client=default,mweb`.

## PO Token

A PO Token (Proof of Origin Token) is a value that YouTube requires to show that a request comes from a genuine client. The official clients generate it with mechanisms inside the browser or the device. yt-dlp cannot generate it by itself.

If a PO Token is required but missing, the formats of that client are removed from the list, or the download fails with `HTTP Error 403`. The `android_vr` warning above is an example. If you specify only the `web` client, no video format remains.

```console
$ yt-dlp --extractor-args 'youtube:player_client=web' -O '%(formats.:.format_id)l' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
WARNING: Only images are available for download. use --list-formats to see them
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
```

yt-dlp itself has no way to produce a PO Token. If you install a plugin called a PO Token Provider, yt-dlp receives tokens from the plugin when it needs them. The plugins are developed separately from the yt-dlp project, and the wiki's [PO Token Guide](https://github.com/yt-dlp/yt-dlp/wiki/PO-Token-Guide) introduces them.

A PO Token has to be generated anew for each video, so obtaining one by hand and passing it with the `po_token` argument is not recommended.

If the default clients work, you do not need to think about PO Tokens. Consider a plugin when formats start to go missing with the default clients, or when the wiki recommends a different client.

## Other arguments

Here are some YouTube extractor arguments you may have occasion to use.

| Argument | Meaning |
|---|---|
| `lang` | Gets the title and description in the translation for the specified language |
| `skip` | Which of `hls`, `dash`, and `translated_subs` to skip downloading |
| `comment_sort` | The order of comments: `top` or `new` |
| `max_comments` | The upper limit on the number of comments to download |
| `formats` | With `missing_pot`, also lists the formats that were removed for lack of a PO Token |

`skip=translated_subs` stops yt-dlp from fetching the list of automatic translations. This avoids `--list-subs` output running to thousands of lines.

`lang` works on videos for which the uploader has provided title translations.

```console
$ yt-dlp --extractor-args 'youtube:lang=ja' -O title URL
```

`youtubetab` is the name of the extractor for playlists and channels. The `approximate_date` argument was used in [`--flat-playlist` / `-a`: get only the list, pass URLs in bulk](../playlist/flat.md).

## Arguments for other sites

YouTube is not the only extractor with arguments. Here are some for Japanese sites.

| Extractor | Argument | Meaning |
|---|---|---|
| `nhkradirulive` | `area` | The region for NHK Radiru Radiru, such as `tokyo` and `osaka`. The default is `tokyo` |
| `tver` | `backend` | The API to use: `streaks` (the default) or `brightcove` |
| `niconicochannelplus` | `max_comments` | The upper limit on the number of comments to download. The default is 120 |
| `generic` | `impersonate` | Imitates the traffic characteristics of a browser when downloading the first page |

The list of arguments is in the EXTRACTOR ARGUMENTS section of the yt-dlp README. These arguments can change or disappear without notice.

## Plugins

yt-dlp lets you add extractors and post-processors as plugins. PO Token Providers use this mechanism too. A plugin is a Python package, and you install it in one of two ways.

- Install it with pip, into the same Python environment as yt-dlp.
- Put it in the configuration directory. Place the plugin's files under `~/.config/yt-dlp/plugins/PACKAGE_NAME/yt_dlp_plugins/`.

You can check which plugins were loaded in the `-v` output.

**Every installed plugin is loaded and run, even if you are not using it. yt-dlp checks nothing about what is inside a plugin.** Install only plugins by authors you trust. If you set the environment variable `YTDLP_NO_PLUGINS` to any value, no plugins are loaded.
