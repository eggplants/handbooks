# プロジェクトの作成

`cdktn init` が作るものは、ディレクトリの形で見ると三つの役割に分かれる。アプリケーションのコード（`main.ts`）、`cdktn` に何をどう動かすかを教える設定（`cdktf.json`）、そして `cdktn` が書き出す生成物（`cdktf.out/` と、プロバイダーのバインディングを置く `.gen/`）である。人が書くのは前の二つで、生成物は `.gitignore` の対象になる。

![`cdktf.json` が `main.ts` の実行方法を決め、実行結果が `cdktf.out/` に、プロバイダーのバインディングが `.gen/` に置かれる](../images/project-layout.svg)

`cdktn` のコマンドはカレントディレクトリの `cdktf.json` を読むところから始まる。`cdktf.json` の `app` がアプリケーションを実行するコマンドである。`cdktn synth` はそれを実行し、アプリケーションが `cdktf.out/` に Terraform の設定を書く。`cdktf.json` に書いた `terraformProviders` と `terraformModules` は、`cdktn get` が `.gen/` にコードを生成するときの入力になる。
