# Unicode and searching Japanese text

`rg` always searches with Unicode enabled. It does not follow the locale settings (`LANG` or `LC_ALL`), so even with `LC_ALL=C`, a Japanese pattern can search UTF-8 files.

```console
$ LC_ALL=C rg -c タスク docs/ja/guide.md
3
```

## `\w` also matches Japanese characters

`\w` matches not only alphanumerics and the underscore but every "word character", including hiragana, katakana, and kanji. Japanese text has almost no spaces or punctuation to act as separators, so `\w+` matches a string as long as a sentence or a phrase.

```console
$ rg -on '\w+' docs/ja/guide.md | head -8
1:acme
1:ガイド
3:acme
3:は小さなタスクランナーである
3:設定ファイル
3:acme
3:toml
3:にタスクを書き
```

## Specify the kind of character

You can specify the kinds of Japanese characters with `\p{Hiragana}`, `\p{Katakana}`, and `\p{Han}`.

```console
$ rg -o '\p{Han}+' docs/ja/guide.md | head -4
小
設定
書
実行
```

**`\p{Katakana}` does not match the prolonged sound mark `ー`.** In Unicode's classification by script, the prolonged sound mark belongs to "Common", not to Katakana. So if you extract `サーバー` with `\p{Katakana}+`, it splits into `サ` and `バ`. To include `ー`, add it to the character class.

```console
$ rg -o '\p{Katakana}+' docs/ja/guide.md
1:ガイド
3:タスクランナ
3:ファイル
3:タスク
5:タスク
7:タスク
7:タイムアウト
8:サ
8:バ
$ rg -o '[\p{Katakana}ー]+' docs/ja/guide.md
1:ガイド
3:タスクランナー
3:ファイル
3:タスク
5:タスク
7:タスク
7:タイムアウト
8:サーバー
```

The second command extracted `タスクランナー` and `サーバー` each as a single word.

## `-w` is not suited to Japanese words

`-w` matches only where the characters before and after are not word characters. Hiragana, katakana, and kanji are all word characters, so if a particle or another word comes right before or after a Japanese word, there is no match.

```console
$ rg -w タスク docs/ja/guide.md
5:## タスク
```

`タスク` appears four times in the text, but only the `## タスク` line matched. On the other lines, `ランナー`, `を`, or `の` follows it directly, so there is no word boundary. If you want to find a Japanese word regardless of the characters around it, do not add `-w`.

## Full-width and half-width, uppercase and lowercase

`-i` makes case not matter by the rules of Unicode. Full-width Latin letters are not distinguished between full-width uppercase and lowercase. Between full-width and half-width, however, there is no match even with `-i`.

```console
$ rg -io 'ａｃｍｅ' docs/ja/guide.md
10:ＡＣＭＥ
$ rg -io 'acme' docs/ja/guide.md
1:acme
3:acme
3:acme
3:acme
10:ACME
```

The first command searched for the full-width `ａｃｍｅ` and matched the full-width uppercase `ＡＣＭＥ`. The second searched for the half-width `acme`. It matched the half-width `ACME` on line 10 but did not match the full-width `ＡＣＭＥ`. `rg` does not normalize characters (for example, by converting full-width to half-width). To search for both the full-width and the half-width form, write both, as in `ACME|ＡＣＭＥ`.

## Dakuten written as combining characters

A string that writes a dakuten (voiced sound mark) or a handakuten (semi-voiced sound mark) as a separate character that combines with the preceding one (U+3099, U+309A) is treated as a different sequence from the precomposed character (`が` is U+304C). Depending on the text, the dakuten may be written in this split form.

```console
$ printf '\u304c\n' | rg -c 'が'
1
$ printf '\u304b\u3099\n' | rg -c 'が'; echo "exit=$?"
exit=1
$ printf '\u304b\u3099\n' | rg -c '\x{304b}\x{3099}'
1
```

The input of the second command is `か` followed by the combining dakuten. Displayed in a terminal, it is indistinguishable from `が`, yet it does not match a pattern that looks for the precomposed `が`. As in the third command, you can find it by specifying the code points.

## `--no-unicode`: limit character classes to ASCII

With `--no-unicode`, character classes such as `\w` and `\d` cover only ASCII. Case-insensitive matching also becomes ASCII-only. You can still write Japanese characters themselves in the pattern.

```console
$ rg --no-unicode -o '\w+' docs/ja/guide.md | head -3
acme
acme
acme
$ rg --no-unicode -c タスク docs/ja/guide.md
3
```

To stop Unicode for only part of the pattern, use `(?-u)`. You also use it when you search byte sequences that are not valid UTF-8 ([`-E`: search encodings other than UTF-8](../encoding/encoding.md)).
