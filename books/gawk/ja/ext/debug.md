# `--lint` / `--profile` / `--debug`: 調べる

結果がおかしい。どこでおかしくなっているのかが分からない。gawk はプログラムの書き方を検査する `--lint`、実行回数を数える `--profile`、1 行ずつ追う `--debug` を持っている。

## `--lint`: 怪しい書き方を警告する

`--lint`（`-L`）を付けると、初期化していない変数の参照、条件式の中の代入、使っていない関数など、間違いの元になりやすい書き方に警告が出る。

```console
$ gawk --lint 'BEGIN { x = 1; print y }'
gawk: cmd. line:1: warning: reference to uninitialized variable `y'
$ gawk --lint 'BEGIN { if (x = 1) print "assign in cond" }'
gawk: cmd. line:1: warning: assignment used in conditional context
assign in cond
$ gawk --lint 'function unused() { } BEGIN { print "run" }'
gawk: warning: function `unused' defined but never called directly
run
```

警告は標準エラー出力に出て、プログラムは動き続ける。`--lint=fatal` にすると、警告を致命的エラーにできる。

## `--profile`: 実行回数を数える

`--profile=ファイル` を付けると、プログラムの整形した写しに、各行が何回実行されたかを書き込む。

```console
$ gawk --profile=prof.out '$3 > 0 { n++ } END { print n }' staff.txt
3
$ tail -n +3 prof.out
	# Rule(s)

     5  $3 > 0 { # 3
     3  	n++
	}
	# END rule(s)

	END {
     1  	print n
	}
```

実行したルールの左に、回数が出る。この例では、`$3 > 0` に合う行は 3 行である。プログラムの整形だけを使いたいときは、`--pretty-print`（`-o`）を使う。実行はされない。

```console
$ gawk -o- 'BEGIN{for(i=0;i<3;i++)s+=i;print s}'
BEGIN {
	for (i = 0; i < 3; i++) {
		s += i
	}
	print s
}
```

## `--debug`: 対話型のデバッガ

`--debug`（`-D`）を付けると、プログラムは、gdb に似たデバッガの上で動く。`break` で停止する位置を決め、`run` で始め、`print` で変数を調べ、`step` で 1 行ずつ進める。

```console
$ cat > sum.awk <<'EOF'
{ total += $3 }
END { print total }
EOF
$ printf 'break sum.awk:2\nrun\nprint total\nstep\nquit\n' | gawk --debug -f sum.awk staff.txt
Breakpoint 1 set at file `sum.awk', line 2
Starting program:
Stopping in END ...
Breakpoint 1, main() at `sum.awk':2
2       END { print total }
total = 44
44
Program exited normally with exit value: 0
```

**`--debug` は、プログラムを `-f` でファイルから渡したときにしか使えない**。コマンドラインに直接書いたプログラムは、デバッグできない。

```console
$ gawk --debug 'BEGIN { print 1 }'
Can only debug programs provided with the `-f' option.
```

端末で使うときは、コマンドを 1 行ずつ入力する。`help` でコマンドの一覧が出る。GNU Readline つきでビルドした gawk なら、履歴や行の編集も使える。
