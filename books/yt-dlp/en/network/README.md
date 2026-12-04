# Tuning the connection and troubleshooting

Most yt-dlp failures happen not inside yt-dlp but in the communication with the site. You cannot get out without going through a proxy. The site refuses connections from anything but a browser. You were downloading one video after another and started getting refused. The connection dropped partway.

## `--proxy`: go through a proxy

If you pass a URL to `--proxy`, all communication goes through that proxy. HTTP, HTTPS, and SOCKS proxies are supported.

```console
$ yt-dlp --proxy http://proxy.example.com:3128 URL
$ yt-dlp --proxy socks5://127.0.0.1:1080 URL
```

When you use SOCKS, write the scheme, as in `socks5://`. If authentication is required, use the form `socks5://USER:PASSWORD@HOST:PORT/`.

Without `--proxy`, the environment variables `HTTP_PROXY`, `HTTPS_PROXY`, and `ALL_PROXY` are used. In an environment where a proxy is set through environment variables, pass an empty string if you want only yt-dlp to connect directly (`--proxy ""`).

If it cannot connect to the proxy, yt-dlp tries several times and then fails with an error.

```console
$ yt-dlp --proxy socks5://127.0.0.1:9 -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
WARNING: [youtube] SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused. Retrying (1/3)...
...
ERROR: [youtube] SkVqJ1SGeL0: Unable to download API page: SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused (caused by TransportError("SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused"))
```

If the text of the error contains the word `Socks` or `Proxy`, the failure is in the connection to the proxy, not to the site.

## Regional restrictions

Some sites show different videos depending on the country or region. Two options are involved.

`--geo-verification-proxy` specifies a proxy used only for the regional check. Some sites check the region of the connection only when you fetch the video's page, and serve the video data from another server without restrictions. For such sites, you can send only the page fetch through a proxy in the target country and download the data directly.

`--xff` sends an IP address from the specified country in the `X-Forwarded-For` HTTP header. The value is a country code (such as `JP` or `US`) or a range of IP addresses in CIDR notation. It works only on sites that trust this header. With the default value `default`, it is used automatically only on sites known to respond to it.

Neither is a method that works on every site. Whether you may get around a regional restriction depends on the site's terms of service and the law of the region.

## `-4` / `-6`: choose the IP version

`-4` (`--force-ipv4`) connects over IPv4 only, and `-6` (`--force-ipv6`) over IPv6 only. On a line with problems on the IPv6 route, where connections are slow or fail, `-4` can sometimes improve things. You can also try it when a site restricts whole IPv6 address ranges.

On a machine with several IP addresses, you can specify the address to connect from with `--source-address`.

## `--impersonate`: imitate a browser's traffic

Some sites tell whether the other end is a browser from the characteristics of the TLS exchange at the start of a connection. yt-dlp's traffic has the characteristics of a Python library, so such sites refuse it with `HTTP Error 403`. Matching the cookies and the User-Agent does not get you through.

`--impersonate` makes the characteristics of the traffic resemble a browser's. It needs a dependency called `curl_cffi`, which most official executables include. With pip, it is installed by `yt-dlp[default,curl-cffi]`.

You can list the targets it can imitate with `--list-impersonate-targets`.

```console
$ yt-dlp --list-impersonate-targets
[info] Available impersonate targets
Client          OS           Source
--------------------------------------
Chrome-133      Macos-15     curl_cffi
Chrome-136      Macos-15     curl_cffi
Safari-17.2     Ios-17.2     curl_cffi
...
Chrome-152      Macos-26     curl_cffi
Chrome-152      Windows-10   curl_cffi
```

If `curl_cffi` is not installed, the `Source` column shows `curl_cffi (unavailable)`, and none of them can be used.

```console
$ yt-dlp --impersonate chrome URL
$ yt-dlp --impersonate chrome:windows-10 URL
```

The value has the form `CLIENT:OS`, and if you leave out the version, as in `chrome`, one is chosen from those available.

On sites where the extractor decides it is needed, yt-dlp imitates a browser automatically without being told. You add `--impersonate` yourself only in limited cases, such as when a site handled by the generic extractor returns 403. Applying it to all traffic can make downloads slow and unstable, so it is better not to put it in the configuration file.

## Add headers

`--add-headers` adds HTTP headers. Pass them in the form `NAME:VALUE`.

```console
$ yt-dlp --add-headers 'Referer:https://example.com/' URL
```

Use it to send a `Referer` to a site that serves the video only to requests that come from a link on a particular page.

## Certificate verification

In an environment where a company proxy inspects traffic, HTTPS certificate verification can fail. If `certifi` is installed, yt-dlp uses the certificates from `certifi` instead of the OS's. To make it use a company certificate registered in the OS, add `--compat-options no-certifi`.

`--no-check-certificates` turns off certificate verification. It stops checking that the other end is genuine, so use it only for isolating a cause.
