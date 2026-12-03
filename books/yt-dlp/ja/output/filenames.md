# `--restrict-filenames` / `--trim-filenames`: ファイル名を制限する

動画の題名にはどんな文字でも入る。引用符、コロン、絵文字、数百文字に及ぶ説明。題名をそのままファイル名にすると、別の OS にコピーできなかったり、シェルスクリプトで扱いにくかったりする。yt-dlp は既定でも最小限の置き換えをしていて、オプションでさらに厳しくできる。

## 既定の置き換え

既定では、Windows のファイル名に使えない文字が、見た目の近い全角の文字に置き換わる。

```console
$ yt-dlp --print title 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
"Caminandes 2: Gran Dillama" - Blender Animated Short
$ yt-dlp --print filename 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
＂Caminandes 2： Gran Dillama＂ - Blender Animated Short [Z4C82eyhwgU].webm
```

`"` が `＂` に、`:` が `：` になっている。置き換えの対象は `"`、`*`、`:`、`<`、`>`、`?`、`|`、`/`、`\` の九つである。Linux や macOS で実行しても同じように置き換わるので、できたファイルはそのまま Windows にコピーできる。

**ファイル名に入る題名は、もとの題名と同じ文字列ではない。** ファイル名から題名を取り出して検索に使う、といった処理はうまくいかない。もとの題名が必要なら、`--print title` や info.json から取る。

## `--restrict-filenames`: ASCII だけにする

`--restrict-filenames` を付けると、ファイル名に使う文字が ASCII の英数字と一部の記号に制限される。空白は `_` になり、`&` や引用符は取り除かれる。

```console
$ yt-dlp --print filename --restrict-filenames 'https://www.youtube.com/watch?v=Z4C82eyhwgU'
Caminandes_2_-_Gran_Dillama_-_Blender_Animated_Short-[Z4C82eyhwgU].webm
```

空白がなくなるので、引用符なしでシェルに渡しても壊れない。ただし、ASCII でない文字はすべて `_` になるか取り除かれる。日本語の題名はほとんど何も残らない名前になる。日本語の動画を扱うなら、題名を名前に使うのをやめて、`-o '%(id)s.%(ext)s'` のように ID を使うほうがよい。

## `--windows-filenames`: Windows の規則に合わせる

`--windows-filenames` は、Windows で使えないパスをさらに避ける。ディレクトリ名やファイル名の末尾にある空白とピリオド、それに残っている使えない文字を `#` に置き換える。Windows で実行するときは、指定しなくてもこの規則が使われる。Linux や macOS でダウンロードしたファイルを Windows に持っていく予定があるなら、付けておくとよい。

## `--trim-filenames`: 長さを制限する

ファイル名の長さには、ファイルシステムごとの上限がある。多くは 255 バイトで、日本語なら 85 文字ほどにあたる。上限を超えると `File name too long` のエラーになる。

`--trim-filenames` に数を渡すと、拡張子を除いた名前がその文字数に切り詰められる。

```console
$ yt-dlp --print filename --trim-filenames 10 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes.webm
```

**切り詰めは名前の末尾から行われるので、末尾にある ID も消える。** 既定のテンプレートは ID を最後に置いているので、長い題名の動画ほど ID が失われる。ID のないファイル名は別の動画と重なることがある。

ID を残したいなら、`--trim-filenames` ではなく、テンプレートの中で題名だけを切り詰める。

```console
$ yt-dlp -o '%(title).100B [%(id)s].%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

`.100B` は、題名を 100 バイト以内に収める。`B` は文字の途中で切らないので、日本語の題名でも壊れた文字ができない。

## 既存のファイルを上書きするか

ファイル名が同じなら、yt-dlp はダウンロードを省く。この動きは三つのオプションで変えられる。

| オプション | 動き |
|---|---|
| `--no-force-overwrites` | 既定。動画は上書きしないが、字幕などの付随するファイルは上書きする |
| `-w`、`--no-overwrites` | どのファイルも上書きしない |
| `--force-overwrites` | すべて上書きする。取り直しになる |
