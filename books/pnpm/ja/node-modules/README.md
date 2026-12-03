# `node_modules` の形

npm に慣れていると、pnpm が作った `node_modules` を開いて驚く。直下には `package.json` に書いた依存しかなく、しかもそれがすべてシンボリックリンクになっている。`debug` が使う `ms` はどこにあるのか。

```console
$ ls -l node_modules | tail -n +2
lrwxrwxrwx 1 alice alice 36 Dec  3 00:30 debug -> .pnpm/debug@4.4.3/node_modules/debug
lrwxrwxrwx 1 alice alice 43 Dec  3 00:30 prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
```

実体は `node_modules/.pnpm` の下にある。pnpm はこのディレクトリを仮想ストア（virtual store）と呼ぶ。パッケージはそれぞれ `名前@バージョン/node_modules/名前` という場所に置かれ、そのパッケージが依存するパッケージは、同じ `node_modules` の中に隣り合うシンボリックリンクとして並ぶ。ファイルを省いて、ディレクトリとリンクだけを描くと次のようになる。

```text
node_modules
├── .bin
│   └── prettier
├── debug -> .pnpm/debug@4.4.3/node_modules/debug
├── prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
└── .pnpm
    ├── debug@4.4.3
    │   └── node_modules
    │       ├── debug
    │       └── ms -> ../../ms@2.1.3/node_modules/ms
    ├── ms@2.1.3
    │   └── node_modules
    │       └── ms
    ├── prettier@3.10.1
    │   └── node_modules
    │       └── prettier
    └── node_modules
        └── ms -> ../ms@2.1.3/node_modules/ms
```

`debug` のコードが `ms` を読むと、Node.js は `debug` の置き場所から親のディレクトリへ `node_modules/ms` を探していき、`.pnpm/debug@4.4.3/node_modules/ms` のリンクを見つける。プロジェクトのコードが `debug` を読むときも同じで、直下の `node_modules/debug` のリンクをたどる。Node.js の決まりどおりにモジュールを探すだけで、各パッケージが自分の依存にたどり着く。

![ストアのファイルがハードリンクで仮想ストアに置かれ、node_modules の直下からシンボリックリンクで指される](../images/store-links.svg)

リンクは 2 種類ある。仮想ストアのパッケージのファイルは、マシンに一つのストアにあるファイルへのハードリンクである（[「ストアとハードリンク」](store.md)）。仮想ストアの中のパッケージどうしと、`node_modules` の直下からは、ディレクトリへのシンボリックリンクでつながる。直下に並ぶのが宣言した依存だけなので、宣言していないパッケージはプロジェクトから読めない（[「宣言していない依存は読めない」](strict.md)）。

依存がどれだけ深くても、仮想ストアの階層は同じ深さで止まる。`foo` が `bar` に、`bar` が `qar` に依存していても、三つは `.pnpm` の下に横に並び、リンクでつながるだけである。

この形を嫌うツールのために、npm と同じ平らな `node_modules` を作ることもできる（[「`nodeLinker`: `npm` と同じ平らな形にする」](hoisted.md)）。
