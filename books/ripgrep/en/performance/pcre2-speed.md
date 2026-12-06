# How PCRE2 changes the speed

Whether you add `-P` can change the speed of a search. However, whether it becomes faster or slower depends on the pattern.

The default engine is a finite automaton, and it has an optimization that looks for literals (fixed strings) first. PCRE2 finds matches by backtracking, but it comes with a JIT compiler. A pattern with many literals tends to be faster with the default engine. For a pattern that has no literals, such as `\w` for word characters or one made only of repetition, PCRE2 can be faster. The official FAQ describes a case, with a large file of English subtitles, in which PCRE2 is slower. When the same pattern as in the FAQ (`^\w{42}$`) was tried with 16.0.0 on a file of about 73 MB (1.5 million lines) containing randomly chosen English words, PCRE2 finished in a shorter time. The data differs, so this does not contradict the result in the FAQ, but PCRE2 is not always slower. Decide by measuring the searches you actually use with `time`.

## The search method changes

To make a search fast, `rg` hands the contents of a file to the engine in bulk wherever it can. Once the position of a match is known, the line boundaries can be found afterward. To use this "fast method", `rg` must be able to tell that the pattern cannot match across a newline. Otherwise, it falls back to a "slow method" that hands the file to the engine one line at a time.

The default engine analyzes the pattern, so it can choose the fast method: it removes the newline from character classes such as `\s`, and it turns a pattern that contains `\n` into an error. The official FAQ explains that PCRE2 has no way to analyze a pattern in the same manner, so `rg` always chooses the slow method with PCRE2. You can check which method was chosen with `--trace`.

```console
$ rg '^\w{42}$' data/big.txt --trace 2>&1 | rg -o 'will use .* line searcher'
will use fast line searcher
$ rg -P '^\w{42}$' data/big.txt --trace 2>&1 | rg -o 'will use .* line searcher'
will use slow line searcher
```

The default engine chose the `fast line searcher` (the fast method), and PCRE2 chose the `slow line searcher` (the slow method).

## Changing the method with `-U`

With `-U` (multiline search), even PCRE2 uses the method that hands the file over in bulk.

```console
$ rg -P -U '^\w{42}$' data/big.txt --trace 2>&1 | rg -o 'searching via.*multiline strategy'
searching via multiline strategy
```

`-U` is an option that lets you write patterns containing newlines, and a match can span lines ([`-U`: search across multiple lines](../pattern/multiline.md)). It is not an option to add just for speed.

## `--no-unicode` and speed

With `--no-unicode`, character classes such as `\w` are limited to the ASCII range ([Unicode and searching Japanese text](../pattern/unicode.md)). On Japanese files, the results change. On the same file as above, adding `--no-unicode` to `-P` hardly changed the time.

## When you do not need lookahead or backreferences

If you do not use lookahead or backreferences, leave out `-P`; the default engine is enough. When you want to decide whether `-P` is needed for each pattern as you go, you can use `--engine auto` ([`-P`: use lookahead and backreferences](../pattern/pcre2.md)).
