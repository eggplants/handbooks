# Release series and choosing a version

You set out to install Asterisk, see 20, 21, 22, 23, and 24 in the download listing, and cannot tell which to pick. Each series has its own support period and update policy.

## Series and types

Asterisk creates a series for each integer major version. Each series is one of two types, which differ in how long they are supported.

- **LTS (Long Term Support)**: receives bug fixes and updates for four years, followed by one year of security fixes only.
- **Standard**: receives updates for at least one year, followed by one year of security fixes only.

LTS and Standard releases alternate, roughly one a year. The schedule for series 20 and later, from Asterisk Versions in the official documentation, is as follows.

| Series | Type | Release | Security fixes only | EOL |
|---|---|---|---|---|
| 20 | LTS | 2022-10-19 | 2026-10-19 | 2027-10-19 |
| 21 | Standard | 2023-10-18 | 2025-10-18 | 2026-10-18 |
| 22 | LTS | 2024-10-16 | 2028-10-16 | 2029-10-16 |
| 23 | Standard | 2025-10-15 | 2026-10-15 | 2027-10-15 |
| 24 | LTS | 2026-11-05 | 2030-10-15 | 2031-10-15 |

Series 21 moved to security fixes only two years after its release because, according to the official documentation, a scheduling mistake kept bug fixes going for two years. Series 24 came out on November 5, 2026, together with updates to series 20, 22, and 23. The official plan is the third Thursday of October (October 15 in 2026), but in practice release candidates (`24.0.0-rc3` and `24.0.0-rc4`) came out on October 22 and 29, and the final release followed on November 5. The schedule moves when a serious problem is found.

## Which to choose

The official documentation recommends the latest LTS if you want stability over a long period, and the latest release if you want new features. This book covers series 24, an LTS.

## How versions are written

A version such as `24.0.0` consists of a major, a minor, and a patch number. Updates within a series (`24.0.1` and so on) are mainly bug fixes and do not break compatibility. The first release of a series is `24.0.0`, and preparatory releases such as `24.0.0-pre1` and `24.0.0-rc4` come before it. In production, use a version without `-pre` or `-rc`.

Some releases have names like `certified-22.8-cert6`. Certified Asterisk is a product for customers who need engineering-level support and an SLA, and Sangoma provides it (source: the FAQ in the official documentation).

## Downloads

Downloads are at <https://downloads.asterisk.org/pub/telephony/asterisk/>. Besides `asterisk-24.0.0.tar.gz` for each release, a supported series has a file named like `asterisk-24-current.tar.gz`, which points to the latest release of that series. Release tags are also on GitHub at [asterisk/asterisk](https://github.com/asterisk/asterisk/releases). Check the version of your Asterisk with `asterisk -V`.
