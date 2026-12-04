# `sha256sum` / `b2sum` / `cksum` / `base64` / `basenc`: hashing and encoding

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

`sha256sum` prints the SHA-256 value of a file (64 hexadecimal digits) and the file name. Identical contents give identical values, and a one-character difference gives a completely different value. The family also includes `sha1sum`, `sha224sum`, `sha384sum`, `sha512sum`, `md5sum`, and `b2sum` (BLAKE2), and `cksum` handles CRCs and digests (selected with `-a`).

## `-c`: verify

Save a list of hash values to a file, and later use `-c` to verify that the files have not changed.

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

`-c` reads the list of values, recomputes each file's hash, and prints `OK` or `FAILED`. If even one differs or cannot be read, the exit status is 1. `--quiet` does not print `OK`, and `--status` prints nothing and returns only the exit status. `--ignore-missing` does not treat a file that is in the list but does not exist as an error.

**`md5sum` and `sha1sum` cannot be used to detect tampering.** It is possible to construct different contents that produce the same value on purpose. They are fine for checking that a file is not corrupted, but to detect malicious changes, use `sha256sum` or stronger.

## Reading from standard input

```console
$ printf 'hello\n' | sha256sum
5891b5b522d5df086d0ff0b110fbd9d21bb4fc7163af34d08286a2e846f6be03  -
$ printf 'hello' | sha256sum | cut -c1-16
2cf24dba5fb0a30e
```

When you pass standard input, `-` is printed in place of the file name. The value changes depending on whether there is a trailing newline character.

## `base64` / `basenc`: convert to text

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

`base64` represents a sequence of bytes with 64 kinds of printable characters. Three bytes become four characters, so the size grows by about 4/3. `-d` decodes it back. By default, it breaks lines every 76 characters; `-w N` changes the width, and `-w 0` turns off line breaks. `basenc` lets you choose among several schemes, such as `--base32`, `--base16`, and `--base64url` (a form that can be used in URLs). `base64url` replaces `+` and `/` with `-` and `_`.

**`base64` is not encryption.** Anyone can reverse it, so it cannot be used to hide secrets.

## In uutils

Files that are in the list but do not exist, and mismatches, are handled the same way; only the order of the two warnings that `-c` prints at the end (the number of files that could not be read, and the number that did not match) is reversed.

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
