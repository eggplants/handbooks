# 動作環境

`terraform` は Go で書かれた単一の実行ファイルで、動かすために入れておくものは少ない。それでも、使う機能によっては足りないと困るものがある。導入の前に、何が要るかを見ておこう。

## 対応する OS と CPU

1.17.3 のリリースには、次の組み合わせの実行ファイルが入っている（`terraform_1.17.3_SHA256SUMS` に載っている 16 個の zip による）。

| OS | CPU |
|---|---|
| macOS | amd64、arm64 |
| Linux | 386、amd64、arm、arm64、s390x |
| Windows | 386、amd64、arm64 |
| FreeBSD | 386、amd64、arm |
| OpenBSD | 386、amd64 |
| Solaris | amd64 |

Windows の arm64 は 1.15.0 から、Linux の s390x は 1.15.4 から、ビルド済みの実行ファイルが配布されている。配布される zip は `terraform_1.17.3_linux_amd64.zip` のように、バージョンと `GOOS_GOARCH` を名前に含む。手元の実行ファイルの `GOOS_GOARCH` は、`terraform version` の 2 行目（`on linux_amd64` など）で確かめられる。

## 実行ファイルのほかに要るもの

実行ファイルそのものは動的ライブラリに依存しない。Linux で `ldd` にかけると、次のように答える。

```console
$ ldd "$(which terraform)"
        not a dynamic executable
$ ls -sh "$(which terraform)"
124M /usr/local/bin/terraform
```

`not a dynamic executable` は、共有ライブラリを読み込まない静的リンクの実行ファイルだという意味である。サイズは 124 MiB（約 130 MB）ほどある。

ほかに必要になるのは、使う機能に応じた次のものである。

- `git`: `source` に Git のリポジトリを指定したモジュールを取得するときに、`terraform` が `git` コマンドを呼び出す。`PATH` に `git` がない環境で `terraform init` を実行すると、取得は失敗する。
- ネットワーク: プロバイダーとモジュールを取得する `terraform init` で使う。ネットワークから切り離された環境でも、プロバイダーは、取得済みのものを置いたミラーがあれば使える（[「CLI 設定ファイル」](../appendix/cli-config.md)）。モジュールにはミラーの設定がないので、ネットワークの内側に取得元を用意するか、ローカルのパスに置く。

`git` がないときの様子を確かめてみよう。`terraform` だけを置いたディレクトリを `PATH` にして、Git から取得するモジュールを宣言する。

```hcl
module "greeting" {
  source = "git::https://example.com/acme/greeting.git"
}
```

```console
$ PATH="$HOME/only-terraform" terraform init
Initializing the backend...

Initializing modules...
Downloading git::https://example.com/acme/greeting.git for greeting...
╷
│ Error: Failed to download module
│
│   on main.tf line 1:
│    1: module "greeting" {
│
│ Could not download module "greeting" (main.tf:1) source code from
│ "git::https://example.com/acme/greeting.git": error downloading
│ 'https://example.com/acme/greeting.git': git must be available and on the
│ PATH
╵
```

## 接続する先

`terraform init` が接続するのは、プロバイダーの配布元（Terraform Registry）と、そこから案内されるダウンロード先である。`hashicorp/random` を一つ取得する `init` を、デバッグログつきで実行して、接続した先を数えると次のようになる。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
  }
}
```

```console
$ cd net
$ TF_LOG=debug terraform init 2>&1 | grep -oE 'https://[a-z.]+' | sort | uniq -c
      3 https://registry.terraform.io
      2 https://releases.hashicorp.com
```

`registry.terraform.io` にはプロバイダーのバージョンと配布先を問い合わせる。プロバイダーの配布物は `releases.hashicorp.com` から取得する。HashiCorp 以外が配布するプロバイダーなら、取得先は別の場所になる。この数え方では、次の節の Checkpoint への問い合わせを `CHECKPOINT_DISABLE=1` で止めてある。

## 新しいバージョンの確認

`terraform` は、コマンドを実行すると、HashiCorp の Checkpoint というサービスに、新しいバージョンが出ていないかと、お知らせがないかを問い合わせる。結果は `~/.terraform.d/checkpoint_cache`（Windows では `%APPDATA%\terraform.d`）に保存され、問い合わせの重複を除くための乱数の識別子が `~/.terraform.d/checkpoint_signature` に書かれる。新しいバージョンが出ていると、`terraform version` の末尾に更新の案内が付く。

この問い合わせは止められる。環境変数 `CHECKPOINT_DISABLE` に空でない値を入れるか、CLI 設定ファイルに `disable_checkpoint = true` を書くと、問い合わせは行われず、`~/.terraform.d` も作られない。`CHECKPOINT_DISABLE=0` でも止まる。値が何であっても、空でなければ止める設定になるからである。ネットワークに出られない環境や、実行例の出力を安定させたいときに使う。本書の実行例はすべて `CHECKPOINT_DISABLE=1` で実行した。
