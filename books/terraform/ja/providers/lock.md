# ロックファイルとアップグレード

`terraform init` は、プロバイダーのバージョンを選んだら、その結果を `.terraform.lock.hcl` に書き残す。次回以降の `init` はそこに記録されたバージョンを使う。チームの全員と CI が同じバージョンのプロバイダーを使うための仕組みである。

![バージョン制約が許す範囲の中から init がバージョンを選び、ロックファイルに記録する。次回以降の init は、ロックファイルのバージョンを使う。-upgrade を付けたときだけ、選び直す](../images/lock.svg)

## ロックファイルの中身

```console
$ mkdir lock
$ cd lock
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.8.1"
    }
  }
}
```

```console
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.8.1...
- Installed hashicorp/random v3.8.1 (signed by HashiCorp)
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.8.1"
  constraints = "3.8.1"
  hashes = [
    "h1:Eexl06+6J+s75uD46+WnZtpJZYRVUMB0AiuPBifK6Jc=",
    "zh:08dd03b918c7b55713026037c5400c48af5b9f468f483463321bd18e17b907b4",
    "zh:0eee654a5542dc1d41920bbf2419032d6f0d5625b03bd81339e5b33394a3e0ae",
    "zh:229665ddf060aa0ed315597908483eee5b818a17d09b6417a0f52fd9405c4f57",
    "zh:2469d2e48f28076254a2a3fc327f184914566d9e40c5780b8d96ebf7205f8bc0",
    "zh:37d7eb334d9561f335e748280f5535a384a88675af9a9eac439d4cfd663bcb66",
    "zh:741101426a2f2c52dee37122f0f4a2f2d6af6d852cb1db634480a86398fa3511",
    "zh:78d5eefdd9e494defcb3c68d282b8f96630502cac21d1ea161f53cfe9bb483b3",
    "zh:a902473f08ef8df62cfe6116bd6c157070a93f66622384300de235a533e9d4a9",
    "zh:b85c511a23e57a2147355932b3b6dce2a11e856b941165793a0c3d7578d94d05",
    "zh:c5172226d18eaac95b1daac80172287b69d4ce32750c82ad77fa0768be4ea4b8",
    "zh:dab4434dba34aad569b0bc243c2d3f3ff86dd7740def373f2a49816bd2ff819b",
    "zh:f49fd62aa8c5525a5c17abd51e27ca5e213881d58882fd42fec4a545b53c9699",
  ]
}
```

`provider` ブロックの中身は次のとおりである。

| 項目 | 意味 |
|---|---|
| `version` | 選んだバージョン |
| `constraints` | 選んだときの、バージョン制約 |
| `hashes` | 取得したプロバイダーの、チェックサム |

`hashes` の `zh:` で始まるものはレジストリが公開している、各プラットフォーム向けの zip ファイルのチェックサムである。`h1:` で始まるものは展開したあとのファイルの内容から計算したチェックサムである。`terraform init` は、ダウンロードしたプロバイダーが、どれかのチェックサムに一致するかを確かめる。一致しなければ、改ざんや破損を疑って、止まる。

ロックファイルは Git などのバージョン管理に入れる。`.terraform/` ディレクトリは入れない。

## ロックされたバージョンが優先される

ロックファイルがあると、制約を緩めても、`init` は、記録されたバージョンを使い続ける。制約を `~> 3.8` に緩める。`3.9.1` を含む範囲だが、ロックの `3.8.1` もこの範囲に入る。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.8"
    }
  }
}
```

```console
$ terraform init -no-color | grep -E 'Reusing|Installing|Installed|Using'
- Reusing version 3.8.1 of hashicorp/random from the dependency lock file
- Using previously-installed hashicorp/random v3.8.1
```

`Reusing version 3.8.1 of hashicorp/random from the dependency lock file` と表示され、制約は `3.9.1` を許しているのに、`3.8.1` のまま使われた。新しいバージョンを取り込むには、`-upgrade` を付ける。

```console
$ terraform init -upgrade -no-color | grep -E 'Finding|Installing|Installed'
- Finding hashicorp/random versions matching "~> 3.8"...
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ grep -E '^  version|constraints' .terraform.lock.hcl
  version     = "3.9.1"
  constraints = "~> 3.8"
```

制約を満たす最新の `3.9.1` が選ばれ、ロックファイルが書き換わった。

制約がロックのバージョンを満たさなくなると、`init` は止まる。制約を `3.8.1` に戻す。

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "3.8.1"
    }
  }
}
```

```console
$ terraform init
Initializing the backend...

Initializing provider plugins...
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
╷
│ Error: Failed to query available provider packages
│
│ Could not retrieve the list of available versions for provider
│ hashicorp/random: locked provider registry.terraform.io/hashicorp/random
│ 3.9.1 does not match configured version constraint 3.8.1; must use terraform
│ init -upgrade to allow selection of new versions
│
│ To see which modules are currently depending on hashicorp/random and what
│ versions are specified, run the following command:
│     terraform providers
╵
```

メッセージは、ロックのバージョンが制約を満たしていないと伝え、`terraform init -upgrade` を使うように案内している。制約に合うバージョンへ、取り込み直す。

```console
$ terraform init -upgrade -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.8.1...
- Installed hashicorp/random v3.8.1 (signed by HashiCorp)
```

## 別のプラットフォームのチェックサムを足す

`terraform init` が書き込む `h1:` のチェックサムは `init` を実行した環境（OS と CPU の組）のものだけである。開発者が macOS、CI が Linux のように、環境が混ざるときは、ロックファイルに、ほかの環境の `h1:` が無い。レジストリから直接ダウンロードするなら、`zh:` で検証できるので、困らない。

プラグインキャッシュのように、展開済みのファイルから取得するときは、`h1:` だけが照合に使われる。ロックファイルに、ほかの環境の `h1:` しかないと、プラグインキャッシュは使われず、プロバイダーはレジストリから取り直される（[「プラグインキャッシュで `terraform init` を速くする」](../recipes/plugin-cache.md)）。ミラーから取得するときも、パッケージはロックファイルのチェックサムと照合される（[「CLI 設定ファイル」](../appendix/cli-config.md)）。

`terraform providers lock` は、指定したプラットフォームのプロバイダーをダウンロードして、チェックサムをロックファイルに追加する。

```console
$ terraform providers lock -platform=linux_arm64 -platform=darwin_arm64 -platform=windows_amd64
- Fetching hashicorp/random 3.8.1 for linux_arm64...
- Retrieved hashicorp/random 3.8.1 for linux_arm64 (signed by HashiCorp)
- Fetching hashicorp/random 3.8.1 for darwin_arm64...
- Retrieved hashicorp/random 3.8.1 for darwin_arm64 (signed by HashiCorp)
- Fetching hashicorp/random 3.8.1 for windows_amd64...
- Retrieved hashicorp/random 3.8.1 for windows_amd64 (signed by HashiCorp)
- Obtained hashicorp/random checksums for linux_arm64; Additional checksums for this platform are now tracked in the lock file
- Obtained hashicorp/random checksums for darwin_arm64; Additional checksums for this platform are now tracked in the lock file
- Obtained hashicorp/random checksums for windows_amd64; Additional checksums for this platform are now tracked in the lock file

Success! Terraform has updated the lock file.

Review the changes in .terraform.lock.hcl and then commit to your
version control system to retain the new checksums.
$ grep -c '"h1:' .terraform.lock.hcl
4
```

`h1:` が 4 行に増えた。実行した環境と、指定した三つのプラットフォームの分である。環境ごとに `init` するたびに、ロックファイルが書き換わるのを避けるために、チームが使う環境を、まとめて `providers lock` で登録しておく。

## ロックファイルを書き換えずに使う

CI ではロックファイルに書かれたバージョンだけを使い、書き換えさせたくない。`-lockfile=readonly` を付けると、`init` は、ロックファイルを更新しない。ロックに無いバージョンが必要なら、エラーで止まる。

```console
$ terraform init -lockfile=readonly -no-color | grep -E 'Reusing|Installing|Installed|Terraform has been'
- Reusing version 3.8.1 of hashicorp/random from the dependency lock file
Terraform has been successfully initialized!
```

ロックファイルを更新するのは、開発者が意図してアップグレードしたときだけにする。
