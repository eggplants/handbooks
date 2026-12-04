# `-h` / `--si` / `--block-size`: size units

`df`, `du`, and `ls -l` all print sizes, and they all accept the same unit options.

```console
$ ls -l big.bin
-rw-r--r-- 1 alice alice 3000000 Nov  3 09:00 big.bin
$ ls -lh big.bin
-rw-r--r-- 1 alice alice 2.9M Nov  3 09:00 big.bin
$ ls -l --si big.bin
-rw-r--r-- 1 alice alice 3.0M Nov  3 09:00 big.bin
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930K Nov  3 09:00 big.bin
$ ls -l --block-size=1M big.bin
-rw-r--r-- 1 alice alice 3 Nov  3 09:00 big.bin
```

`-h` writes sizes in units of 1024, using `K`, `M`, and `G` (`1.0K` is 1024 bytes), and `--si` writes them in units of 1000, using `k`, `M`, and `G` (`1.0k` is 1000 bytes). `--block-size=SIZE` states the number and the unit explicitly: `K` means 1024 bytes, and `KB` means 1000 bytes. In every case, the value is rounded up to an integer or to one decimal place.

![Whether the unit is based on 1024 or on 1000](../images/units.svg)

## Setting defaults with environment variables

If you do not want to add an option every time, set the default with an environment variable. `DF_BLOCK_SIZE`, `DU_BLOCK_SIZE`, and `LS_BLOCK_SIZE` apply to one command each, and `BLOCK_SIZE` applies to all three. The command-specific variable takes precedence. Setting `POSIXLY_CORRECT` changes the default of `df` and `du` from 1024 bytes to 512 bytes.

```console
$ df --output=size . 
1K-blocks
    65536
$ DF_BLOCK_SIZE=1M df --output=size .
1M-blocks
       64
$ DF_BLOCK_SIZE=1M BLOCK_SIZE=1K df --output=size .
1M-blocks
       64
$ POSIXLY_CORRECT=1 df --output=size .
512B-blocks
     131072
```

## `numfmt`: convert numbers afterward

`numfmt` converts numbers given on standard input or as arguments, in both directions between numbers with units and numbers without.

```console
$ numfmt --to=iec 1048576
1.0M
$ numfmt --to=si 1000000
1.0M
$ numfmt --from=iec 4K
4096
$ du -b big.bin | numfmt --to=iec --field=1
2.9M big.bin
$ ls -l big.bin | numfmt --field=5 --to=iec
-rw-r--r-- 1 alice alice    2.9M Nov  3 09:00 big.bin
```

## In uutils

The unit options mostly work the same way. What differs is the display with `--block-size` and the way environment variables are read. GNU prints `64M`, with the `M` attached, for `df -BM`, and `65536K` for `BLOCK_SIZE=K`.

```console
$ df -BM --output=size .
1M-blocks
      64M
$ BLOCK_SIZE=K df --output=size .
1K-blocks
   65536K
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930K Nov  3 09:00 big.bin
```

For the same commands, uutils prints `64` and `65536`, without units. The `2930K` of `ls -l --block-size=K` also becomes `2930`. A script that reads size values should watch out for this difference.

```console
$ df -BM --output=size .
1M-blocks
       64
$ BLOCK_SIZE=K df --output=size .
1K-blocks
    65536
$ ls -l --block-size=K big.bin
-rw-r--r-- 1 alice alice 2930 Nov  3 09:00 big.bin
```
