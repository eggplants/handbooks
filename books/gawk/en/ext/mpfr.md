# `-M`: calculate with arbitrary precision

In multiplications of large integers and calculations with many decimal digits, gawk's default arithmetic (double-precision floating point) introduces errors at some point. With `-M` (`--bignum`), gawk calculates with higher precision using the MPFR and GMP libraries. In a gawk built without MPFR, `-M` is ignored and a warning appears.

## Default arithmetic versus `-M`

```console
$ gawk 'BEGIN { print 2^53 + 1, 2^100 }'
9007199254740992 1267650600228229401496703205376
$ gawk -M 'BEGIN { print 2^53 + 1, 2^100 }'
9007199254740993 1267650600228229401496703205376
```

In double precision, integers beyond 2 to the 53rd power cannot be represented exactly. With `-M`, integers are calculated with any number of digits.

```console
$ gawk -M 'function fact(n) { return n <= 1 ? 1 : n * fact(n - 1) } BEGIN { print fact(30) }'
265252859812191058636308480000000
$ gawk 'function fact(n) { return n <= 1 ? 1 : n * fact(n - 1) } BEGIN { print fact(30) }'
265252859812191032188804700045312
```

## `PREC`: set the precision of decimals

Specify the precision of decimals in bits in the special variable `PREC`. The default is 53 bits, the same as double precision.

```console
$ gawk -M -v PREC=200 'BEGIN { printf "%.50f\n", sqrt(2) }'
1.41421356237309504880168872420969807856967187537695
$ gawk 'BEGIN { printf "%.50f\n", sqrt(2) }'
1.41421356237309514547462185873882845044136047363281
```

**When you output a number with `print`, it is rounded to the number of digits of `OFMT` (default `%.6g`), even with `-M`.** To see the result of the higher precision, specify the number of digits with `printf`.

```console
$ gawk -M 'BEGIN { PREC = 200; print sqrt(2) }'
1.41421
$ gawk -M 'BEGIN { PREC = 200; printf "%.50f\n", sqrt(2) }'
1.41421356237309504880168872420969807856967187537695
```

You can check the initial value of `PREC` and `ROUNDMODE`, which sets the rounding mode, as follows.

```console
$ gawk -M 'BEGIN { print PREC, ROUNDMODE }'
53 N
```

## Caution: speed

Arbitrary-precision arithmetic is slower than double precision. In the environment used for this book, 5 million decimal additions took about 0.3 seconds by default and about 1.0 second with `-M`. Avoid adding `-M` to ordinary calculations all the time, and use it only where you need the precision.

## Caution: maintenance status

Since 5.2.0, arbitrary-precision arithmetic has been a feature "on parole." The main maintainer does not maintain it; a volunteer on the development team has taken it over. If that situation changes, the feature will be removed from gawk. For scripts you intend to use for a long time, also consider a way of writing them that does not depend on `-M`.
