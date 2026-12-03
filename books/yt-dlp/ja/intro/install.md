# `yt-dlp` の導入

yt-dlp の入れ方は大きく三つある。公式の実行ファイルを置く、pip で入れる、OS のパッケージマネージャーで入れる、である。どれを選ぶかで、更新の方法と、最新版が届くまでの早さが変わる。動画サイトの変更に追従するツールなので、更新が遅い入れ方を選ぶと、直っているはずの不具合に長く付き合うことになる。

## 公式の実行ファイル

[リリースページ](https://github.com/yt-dlp/yt-dlp/releases)から、OS に合ったファイルをダウンロードして、PATH の通ったディレクトリに置く。

| ファイル | 対象 |
|---|---|
| `yt-dlp.exe` | Windows（x64） |
| `yt-dlp_macos` | macOS |
| `yt-dlp_linux` | Linux（x86_64、glibc） |
| `yt-dlp` | Python が入っている Linux や BSD |

Linux や macOS では次のようにダウンロードして実行できるようにする。

```console
$ curl -L https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp -o ~/.local/bin/yt-dlp
$ chmod a+rx ~/.local/bin/yt-dlp
```

公式の実行ファイルは `-U` で自分自身を更新できる。Python のパッケージの依存と `yt-dlp-ejs` も同梱されている。ffmpeg と JavaScript ランタイムは含まれないので、別に入れる（[「動作環境」](requirements.md)）。

## pip

Python の環境があるなら、PyPI のパッケージを入れられる。

```console
$ python3 -m pip install -U "yt-dlp[default]"
```

`[default]` を付けると、`yt-dlp-ejs` を含む推奨の依存が一緒に入る。付けなければ yt-dlp の本体だけが入る。`curl-cffi` を足すと `--impersonate` が使えるようになり、`deno` を足すと Deno も pip で入る。

```console
$ python3 -m pip install -U "yt-dlp[default,curl-cffi,deno]"
```

更新は入れたときと同じコマンドをもう一度実行する。

## Homebrew

```console
$ brew install yt-dlp
```

更新は `brew upgrade yt-dlp` で行う。

## そのほかのパッケージマネージャー

次のパッケージマネージャーにも yt-dlp のパッケージがある。どれも yt-dlp のプロジェクトとは別の人が管理しているので、最新版になるまでに時間がかかることがある。

| パッケージマネージャー | コマンド |
|---|---|
| pacman | `sudo pacman -Syu yt-dlp` |
| Snap | `sudo snap install --edge yt-dlp` |
| MacPorts | `sudo port install yt-dlp` |
| apk | `doas apk -U add yt-dlp` |
| Scoop | `scoop install yt-dlp` |
| Chocolatey | `choco install yt-dlp` |
| winget | `winget install --source winget --id yt-dlp.yt-dlp` |

パッケージが `yt-dlp-ejs` を含んでいるかは、パッケージによって違う。含んでいないときの対処は[「YouTube からダウンロードする」](../youtube/README.md)にある。

## 入ったことを確かめる

```console
$ yt-dlp --version
2026.11.23
```

バージョンは日付で、リリースされた年、月、日を表す。

## `-U` / `--update-to`: 更新する

公式の実行ファイルは `-U`（`--update`）で最新版に置き換わる。

```console
$ yt-dlp -U
Latest version: stable@2026.11.23 from yt-dlp/yt-dlp
yt-dlp is up to date (stable@2026.11.23 from yt-dlp/yt-dlp)
```

pip やパッケージマネージャーで入れた yt-dlp は、自分自身を置き換えられない。新しいバージョンがあっても、入れたときの方法で更新するよう促すエラーになる。

```console
$ yt-dlp --update-to nightly
Current version: stable@2026.11.23 from yt-dlp/yt-dlp
Latest version: nightly@2026.12.02.233149 from yt-dlp/yt-dlp-nightly-builds
ERROR: You installed yt-dlp from a manual build or with a package manager; Use that to update
```

この出力にある `stable` と `nightly` はリリースチャンネルの名前である。チャンネルは三つある。

| チャンネル | 出る頻度 | 性格 |
|---|---|---|
| `stable` | およそ月に一度 | 既定。`nightly` や `master` の利用者が試した変更が入る |
| `nightly` | 変更のあった日ごと | 開発の途中経過。ふだん使う人にはこれが勧められている |
| `master` | master ブランチへの push ごと | 最新の修正がすぐ入るが、不具合も入りやすい |

`stable` は名前から受ける印象と違い、サイトの変更への追従がいちばん遅い。`stable` で失敗する動画が `nightly` では取れる、ということがよくある。不具合を報告する前にも、`nightly` で試すことが求められている。

`--update-to` でチャンネルやバージョンを指定して入れ替えられる。

| 書き方 | 動き |
|---|---|
| `--update-to nightly` | `nightly` チャンネルに切り替えて、その最新版にする |
| `--update-to stable@2026.11.23` | `stable` チャンネルの、そのタグのバージョンにする |
| `--update-to 2026.11.23` | いまのチャンネルの、そのタグのバージョンにする |

一度切り替えると、以後の `-U` はそのチャンネルの中で更新する。pip で `nightly` を入れるには、`--pre` を付ける。

```console
$ python3 -m pip install -U --pre "yt-dlp[default]"
```

**90 日より古いバージョンを使っていると、yt-dlp は実行のたびに更新を促す警告を出す。** 設定ファイルやコマンドに `--no-update` を書くと、この警告は出なくなる。

## シェルの補完

bash、zsh、fish の補完ファイルが用意されている。PyPI のパッケージは補完ファイルを環境の `share/` の下（bash なら `share/bash-completion/completions/yt-dlp`）に置く。公式の実行ファイルには含まれないので、リリースページの `yt-dlp.tar.gz` から `completions/` の下のファイルを取り出して、シェルの補完のディレクトリに置く。
