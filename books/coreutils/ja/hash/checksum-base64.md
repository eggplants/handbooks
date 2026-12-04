# `sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: ハッシュと符号化

```console
$ sha256sum a.txt
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  a.txt
$ sha256sum a.txt b.txt c.txt
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  a.txt
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  b.txt
165e3927cb9dc09c3a04bd2885de5029c8ec7c16ae2f7ff275dee5a1bf2595f3  c.txt
$ md5sum a.txt
b1946ac92492d2347c6235b4d2611184  a.txt
$ sha1sum a.txt
f572d396fae9206628714fb2ce00f72e94f2258f  a.txt
$ b2sum a.txt | cut -c1-32
f60ce482e5cc1229f39d71313171a8d9
$ cksum a.txt
3015617425 6 a.txt
```

`sha256sum` はファイルの SHA-256 の値（16 進で 64 桁）とファイル名を出す。同じ中身なら同じ値になり、1 文字違えば、まったく違う値になる。同族には `sha1sum`、`sha224sum`、`sha384sum`、`sha512sum`、`md5sum`、`b2sum`（BLAKE2）があり、`cksum` は CRC やダイジェスト（`-a` で選ぶ）を扱う。

## `-c`: 検証する

ハッシュの値の一覧をファイルに保存して、あとで `-c` で、ファイルが変わっていないかを検証する。

```console
$ sha256sum a.txt b.txt > SHA256SUMS
$ cat SHA256SUMS
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  a.txt
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  b.txt
$ sha256sum -c SHA256SUMS
a.txt: OK
b.txt: OK
$ printf 'changed\n' > b.txt; sha256sum -c SHA256SUMS; echo $?
a.txt: OK
b.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
1
$ sha256sum -c --quiet SHA256SUMS; echo $?
b.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
1
$ sha256sum --status -c SHA256SUMS; echo $?
1
$ mv a.txt a.bak; sha256sum -c SHA256SUMS; echo $?
sha256sum: a.txt: No such file or directory
a.txt: FAILED open or read
b.txt: FAILED
sha256sum: WARNING: 1 listed file could not be read
sha256sum: WARNING: 1 computed checksum did NOT match
1
$ sha256sum -c --ignore-missing SHA256SUMS; echo $?
b.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
sha256sum: SHA256SUMS: no file was verified
1
```

`-c` は値の一覧を読み、各ファイルを再計算して、`OK` か `FAILED` を出す。一つでも違うか読めなければ、終了ステータスは 1 になる。`--quiet` は`OK` を出さず、`--status` は何も出さずに終了ステータスだけを返す。`--ignore-missing` は一覧にあるのに存在しないファイルを、エラーにしない。

**`md5sum` と `sha1sum` は改ざんの検出には使えない。** 同じ値になる別の中身を、意図して作ることができるからである。壊れていないかの確認なら使えるが、悪意のある変更を検出したいなら、`sha256sum` 以上を使う。

## 標準入力から読む

```console
$ printf 'hello\n' | sha256sum
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  -
$ printf 'hello' | sha256sum | cut -c1-16
2cf24dba5fb0a30e
```

標準入力を渡すと、ファイル名の代わりに `-` が出る。末尾の改行が 1 文字あるかないかで、値が変わる。

## `base64` / `basenc`: テキストに変換する

```console
$ printf 'hello world' | base64
aGVsbG8gd29ybGQ=
$ printf 'aGVsbG8gd29ybGQ=' | base64 -d; echo
hello world
$ printf '\x00\x01\x02\xff' | base64
AAEC/w==
$ head -c 60 /dev/zero | base64 -w 20
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
AAAAAAAAAAAAAAAAAAAA
$ printf 'hello world' | base32
NBSWY3DPEB3W64TMMQ======
$ printf 'hello world' | basenc --base16
68656C6C6F20776F726C64
$ printf '\xfb\xff\xfe' | base64
+//+
$ printf '\xfb\xff\xfe' | basenc --base64url
-__-
$ printf 'hello' | basenc --base2msbf
0110100001100101011011000110110001101111
```

`base64` はバイト列を、64 種類の印字できる文字で表す。3 バイトが 4 文字になるので、大きさは約 4/3 倍になる。`-d` で元に戻す。既定では 76 文字ごとに改行する。`-w N` で桁数を変え、`-w 0` で改行しない。`basenc` は`--base32`、`--base16`、`--base64url`（URL で使える形）など、複数の方式を選ぶ。`base64url` は`+` と `/` を `-` と `_` に置き換える。

**`base64` は暗号ではない。** 誰でも元に戻せるので、秘密を隠す目的には使えない。

## uutils では

一覧にあるのに存在しないファイルと不一致の扱いは同じで、`-c` が最後に出す二つの警告（読めなかったファイルの数と、一致しなかった数）の順番だけが逆になる。

```console
$ sha256sum a.txt
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  a.txt
$ sha256sum -c SHA256SUMS; echo $?
a.txt: OK
b.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
1
$ mv a.txt a.bak; sha256sum -c SHA256SUMS; echo $?
sha256sum: a.txt: No such file or directory
a.txt: FAILED open or read
b.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
sha256sum: WARNING: 1 listed file could not be read
1
$ b2sum a.txt | cut -c1-32
f60ce482e5cc1229f39d71313171a8d9
$ cksum a.txt
3015617425 6 a.txt
$ printf 'hello world' | base64
aGVsbG8gd29ybGQ=
$ printf '\xfb\xff\xfe' | basenc --base64url
-__-
```
