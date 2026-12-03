# 設定ファイル

使い方が固まってくると、毎回同じオプションを打つことになる。720p まで、保存先は `~/Videos`、字幕は日本語と英語。これらを設定ファイルに書いておけば、コマンドラインは URL だけで済む。

yt-dlp の設定ファイルは独自の書式を持たない。コマンドラインのオプションを、そのまま書き並べたものである。

```sh
# ~/.config/yt-dlp/config に書く

# 720p までの動画を取る
-S res:720

# 保存先とファイル名
-P ~/Videos
-o "%(uploader)s/%(title)s [%(id)s].%(ext)s"

# 字幕があれば埋め込む
--embed-subs
--sub-langs "ja,en"
```

この設定があると、URL を渡すだけで保存先とファイル名が変わる。

```console
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Blender/Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

## 書き方の決まり

- 一行にいくつオプションを書いてもよく、改行は空白と同じに扱われる。
- 空白を含む値はシェルと同じように引用符で囲む。
- `#` から行末まではコメントになる。行の途中の `#` も引用符の外にあればコメントの始まりになる。
- `~` や環境変数は、パスを受け取るオプション（`-P`、`-o`、`--config-locations` など）の値の中で展開される。
- シェルを通さないので、`*` の展開やコマンド置換は働かない。

文字コードは、ファイルの先頭に BOM があればそれに従い、なければ OS のロケールの文字コードとして読まれる。別の文字コードで書くときは、ファイルの一行目を `# coding: shift-jis` のようにする。この行の前には空白を含めて何も置けない。

## 読まれる場所

yt-dlp は起動のたびに、次の四つの種類の設定ファイルを探す。

![コマンドライン、ポータブル、ホーム、ユーザー、システムの順に優先され、同じオプションは上のものが勝つ](../images/config-order.svg)

| 種類 | 場所 |
|---|---|
| ポータブル | 実行ファイルと同じディレクトリの `yt-dlp.conf` |
| ホーム | `-P` で指定した保存先の `yt-dlp.conf`。`-P` がなければカレントディレクトリ |
| ユーザー | `~/.config/yt-dlp/config` など |
| システム | `/etc/yt-dlp.conf`、`/etc/yt-dlp/config`、`/etc/yt-dlp/config.txt` |

四つのうち、見つかったものはすべて読まれる。同じオプションが複数の場所にあるときは、この表で上にあるものが優先され、コマンドラインに書いたものがいちばん強い。

ユーザーの設定ファイルの候補は多い。Linux と macOS では次の順に探される。

1. `~/.config/yt-dlp.conf`
2. `~/.config/yt-dlp/config`
3. `~/.config/yt-dlp/config.txt`
4. `~/yt-dlp.conf`
5. `~/yt-dlp.conf.txt`
6. `~/.yt-dlp/config`
7. `~/.yt-dlp/config.txt`

`XDG_CONFIG_HOME` が設定されていれば、`~/.config` の代わりにそのディレクトリが使われる。Windows では 3 と 4 のあいだに `%APPDATA%\yt-dlp.conf`、`%APPDATA%\yt-dlp\config`、`%APPDATA%\yt-dlp\config.txt` が入る。

**ユーザーの設定ファイルは、最初に見つかった一つだけが読まれる。** `~/.config/yt-dlp/config` と `~/yt-dlp.conf` の両方があると、後者は何も表示されずに無視される。設定が反映されないときは、別の場所に古いファイルが残っていないかを疑う。

## どのファイルが読まれたかを確かめる

`-v` を付けると、出力の先頭に、読まれた設定と、そこから取り出されたオプションが表示される。

```console
$ yt-dlp -v --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -2
[debug] Command-line config: ['-v', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
```

設定が思ったとおりに働かないときは、まずこの行を見る。ファイルが読まれているか、引用符の付け方でオプションが意図しない形に分かれていないかが分かる。

## コマンドラインで上書きする

設定ファイルのオプションは、コマンドラインに同じオプションを書けば上書きされる。

```console
$ yt-dlp -o '%(id)s.%(ext)s' -S res:480 --print filename --print format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/SkVqJ1SGeL0.webm
397+251
```

ファイル名の形と解像度はコマンドラインのものになり、保存先の `-P ~/Videos` は設定ファイルのものが残っている。

オンにするオプションには、打ち消すオプションが対になっている。設定ファイルに `--embed-subs` と書いてあっても、コマンドラインに `--no-embed-subs` と書けば、その実行では埋め込まれない。

設定ファイルをまるごと無視するには `--ignore-config` を付ける。

```console
$ yt-dlp --ignore-config --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

スクリプトから yt-dlp を呼ぶときは、`--ignore-config` を付けておくとよい。実行する人の設定ファイルによって、スクリプトの動きが変わるのを防げる。

## ディレクトリごとの設定

ホームの設定ファイルは保存先のディレクトリに置く `yt-dlp.conf` である。`-P` を付けなければ、カレントディレクトリのものが読まれる。

```console
$ cat yt-dlp.conf
# このディレクトリでは題名だけの名前にする
-o "%(title)s.%(ext)s"
$ yt-dlp -v --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -3
[debug] Command-line config: ['-v', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] Home config "yt-dlp.conf": ['-o', '%(title)s.%(ext)s']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
/home/alice/Videos/Caminandes 3： Llamigos.webm
```

ホームの設定はユーザーの設定より優先されるので、`-o` はこのディレクトリのものが使われた。音楽用のディレクトリには音声を取り出す設定、講義用のディレクトリには字幕を付ける設定、というように使い分けられる。

**カレントディレクトリに `yt-dlp.conf` があると、何も指定しなくても読まれる。** 人から受け取ったディレクトリや、展開したアーカイブの中で yt-dlp を実行するときは、`yt-dlp.conf` がないかを確かめる。設定ファイルには `--exec` も書けるので、意図しないコマンドが実行されることがありうる。

## `--config-locations`: 設定ファイルを指定する

`--config-locations` は、指定したファイルを設定として読む。用途ごとの設定を別のファイルにしておき、必要なときだけ読ませる使い方ができる。

```console
$ cat ~/conf/music.conf
-x
--audio-format mp3
$ yt-dlp -v --config-locations ~/conf/music.conf --print filename 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -3
[debug] Command-line config: ['-v', '--config-locations', '/home/alice/conf/music.conf', '--print', 'filename', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] | Config "/home/alice/conf/music.conf": ['-x', '--audio-format', 'mp3']
[debug] User config "/home/alice/.config/yt-dlp/config": ['-S', 'res:720', '-P', '~/Videos', '-o', '%(uploader)s/%(title)s [%(id)s].%(ext)s', '--embed-subs', '--sub-langs', 'ja,en']
```

指定したファイルに加えて、ユーザーの設定も読まれている。指定したファイルだけを使いたいときは、`--ignore-config` を一緒に付ける。`--ignore-config` は、`--config-locations` で指定したもの以外を読まなくする。

ディレクトリを渡すと、その中の `yt-dlp.conf` が読まれる。`-` を渡すと標準入力から読む。`--config-locations` は設定ファイルの中にも書けるので、共通の設定を別のファイルに分けて、複数の設定から読み込める。

設定ファイルの中に `--ignore-config` を書くと、それより優先度の低い設定ファイルは読まれなくなる。ポータブルの設定に書けば、ホーム、ユーザー、システムの設定が読まれない。
