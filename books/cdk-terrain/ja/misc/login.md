# `cdktn login`: HCP Terraform にログインする

HCP Terraform（旧 Terraform Cloud）や Terraform Enterprise を状態の保存先にするには、API トークンが要る。`cdktn login` は、そのトークンを取得して、Terraform が読む認証情報のファイルに保存する。本書では HCP Terraform のアカウントを使わないので、このコマンドは動かしていない。以降の動作は、`cdktn` のソースを読んで確かめたものである。

```console
$ cdktn login
```

実行すると、ブラウザーでトークンの作成ページ（`https://app.terraform.io/app/settings/tokens?source=terraform-login`）を開き、トークンの入力を求める。入力した文字は `*` で伏せられる。トークンは `~/.terraform.d/credentials.tfrc.json` に平文で保存される。このファイルは、`terraform login` が使うファイルと同じなので、あとから `terraform` や `tofu` でも、同じトークンが使われる。

Terraform Enterprise を使うときは、`--tfe-hostname` にホスト名を渡す。

```console
$ cdktn login --tfe-hostname tfe.example.com
```

端末のない環境では保存しておいたトークンを標準入力から渡せる。

```console
$ cat my-token.txt | cdktn login
```

`cdktn init` を `--local` なしで実行したときも、同じログインの流れが始まる（[「`cdktn init`: プロジェクトを作る」](../basics/init.md)）。トークンがすでに保存されていて有効なら、ログインの手順は省かれる。
