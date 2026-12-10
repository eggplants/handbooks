# プラグインキャッシュで `terraform init` を速くする

プロバイダーは `terraform init` で、作業ディレクトリの `.terraform/` へ保存される。同じプロバイダーを使う作業ディレクトリが 10 個あれば、10 回ダウンロードして、10 個分のディスクを使う。**プラグインキャッシュ**はプロバイダーを共有のディレクトリに一つだけ置き、各作業ディレクトリからそれを指すようにする仕組みである。

![プラグインキャッシュがないと、作業ディレクトリごとにプロバイダーをダウンロードする。キャッシュがあると、1 回だけダウンロードして、各作業ディレクトリは、キャッシュの中のプロバイダーを指す](../images/plugin-cache.svg)

## キャッシュがないとき

まず、キャッシュを使わずに、プロバイダーを二つ入れてみる。

```console
$ mkdir cache-demo
$ cd cache-demo
$ mkdir plain first second
```

```hcl
terraform {
  required_providers {
    random = {
      source  = "hashicorp/random"
      version = "~> 3.9"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}
```

```console
$ cd plain
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ du -sh .terraform
35M     .terraform
```

`.terraform` がプロバイダーの実体を持つので、35 MB ほどになる。別のディレクトリで同じプロバイダーを使えば、もう一度ダウンロードされて、同じだけの容量を使う。

## 環境変数で指定する

キャッシュのディレクトリを作り、環境変数 `TF_PLUGIN_CACHE_DIR` に指定する。

```console
$ mkdir -p /home/alice/.terraform.d/plugin-cache
$ export TF_PLUGIN_CACHE_DIR=/home/alice/.terraform.d/plugin-cache
$ cd ../first
$ cp ../plain/main.tf .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
```

キャッシュは空だったので、プロバイダーはダウンロードされて、キャッシュに置かれた。キャッシュの中は、レジストリのホスト名、名前空間、プロバイダー名、バージョンの順にディレクトリが並び、その下に、`linux_amd64` のようなプラットフォームのディレクトリがある。次の出力は、バージョンのディレクトリまでを示している。

```console
$ find /home/alice/.terraform.d/plugin-cache -mindepth 3 -maxdepth 4 | sort
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random/3.9.1
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/time
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/time/0.14.2
```

別の作業ディレクトリで同じプロバイダーを使うと、今度はキャッシュのものが使われる。実際のプロジェクトでは、ロックファイルがリポジトリに入っている。ここでは、`first` のロックファイルをコピーして、同じ状態にする。

```console
$ cd ../second
$ cp ../first/main.tf ../first/.terraform.lock.hcl .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
```

`Using ... from the shared cache directory` と表示されて、ダウンロードはされなかった。`.terraform` の大きさを見る。

```console
$ du -sh .terraform
40K     .terraform
$ du -shL .terraform
35M     .terraform
```

`du -sh` はリンクをたどらずに数えるので、40 KB である。`-L` を付けるとリンク先まで数えて、35 MB になる。`.terraform` の中のプロバイダーはキャッシュの中の同じディレクトリを指すリンクである。

```console
$ readlink .terraform/providers/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64
/home/alice/.terraform.d/plugin-cache/registry.terraform.io/hashicorp/random/3.9.1/linux_amd64
```

## ディレクトリがないとき

`TF_PLUGIN_CACHE_DIR` に存在しないディレクトリを指定すると、`Error` が表示される。ただし `init` は止まらず、終了コードも 0 である。Terraform がディレクトリを作り、そこへプロバイダーを置く。

```console
$ cd ..
$ mkdir missing
$ cp plain/main.tf missing/
$ cd missing
$ export TF_PLUGIN_CACHE_DIR=/home/alice/cache-not-yet
$ terraform init -no-color > init.log 2>&1; echo "終了コード: $?"
終了コード: 0
$ grep -E 'Error|Installing|Installed' init.log
│ Error: The specified plugin cache dir /home/alice/cache-not-yet cannot be opened: stat /home/alice/cache-not-yet: no such file or directory
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ ls /home/alice/cache-not-yet
registry.terraform.io
```

## CLI 設定ファイルで指定する

毎回環境変数を設定するのが面倒なら、CLI 設定ファイルの `plugin_cache_dir` に書く。CLI 設定ファイルはホームディレクトリの `.terraformrc` である（[「CLI 設定ファイル」](../appendix/cli-config.md)）。値に含まれる `$HOME` のような環境変数は、展開される。

```hcl
plugin_cache_dir = "$HOME/.terraform.d/plugin-cache"
```

環境変数 `TF_PLUGIN_CACHE_DIR` が設定されているときは、そちらが優先される。設定ファイルの設定が使われることを確かめるために、環境変数を空にして試す。

```console
$ cd ..
$ mkdir by-rc
$ export TF_PLUGIN_CACHE_DIR=
$ cd by-rc
$ cp ../first/main.tf ../first/.terraform.lock.hcl .
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
```

## ロックファイルとの関係

ロックファイルに、そのプロバイダーの記録がないと、キャッシュに同じバージョンがあっても、Terraform はキャッシュのパッケージを使わず、レジストリから取り直して、キャッシュに置き直す。ロックファイルにはほかのプラットフォーム用を含めて、できるだけ多くのチェックサムを記録したいからである。

```console
$ cd ..
$ mkdir no-lock
$ cp first/main.tf no-lock/
$ cd no-lock
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
$ grep -c 'zh:' .terraform.lock.hcl
26
```

キャッシュにあるのに、`Installing` と表示された。取り直したパッケージはキャッシュに置かれ、`.terraform` はそこへのリンクになる。ロックファイルには、`zh:` で始まるチェックサムがプロバイダーごとにいくつも入った（[「ロックファイルとアップグレード」](../providers/lock.md)）。

ロックファイルに `h1:` のチェックサムがあっても、キャッシュの中のパッケージと一致しなければ、同じことが起きる。キャッシュにあるパッケージは使われず、プロバイダーはレジストリから取り直される。macOS で作ったロックファイルを Linux の CI で使うと、この状態になる。別の環境で作ったロックファイルを真似るために、`h1:` を別の値に書き換えて試す。

```console
$ cd ..
$ mkdir other-platform
$ cp first/main.tf other-platform/
$ cd other-platform
$ sed 's/"h1:[^"]*"/"h1:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="/' ../first/.terraform.lock.hcl > .terraform.lock.hcl
$ terraform init -no-color | grep -E 'Reusing|Installing|Installed|Using'
- Reusing version 3.9.1 of hashicorp/random from the dependency lock file
- Reusing version 0.14.2 of hashicorp/time from the dependency lock file
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (signed by HashiCorp)
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
$ grep -c 'h1:' .terraform.lock.hcl
4
```

`Installing` と表示された。`h1:` は 4 行になった。二つのプロバイダーのそれぞれに、書き換えた値と、いまの環境の値が並んでいる。

### 記録がなくてもキャッシュを使う

ロックファイルに記録のないプロバイダーについて、キャッシュのパッケージをそのまま使いたいときは、CLI 設定ファイルに `plugin_cache_may_break_dependency_lock_file = true` を書く。環境変数 `TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE` に `1` を入れても同じである。

```hcl
plugin_cache_dir                            = "$HOME/.terraform.d/plugin-cache"
plugin_cache_may_break_dependency_lock_file = true
```

```console
$ cd ..
$ mkdir may-break
$ cp first/main.tf may-break/
$ cd may-break
$ terraform init -no-color | grep -E 'Installing|Installed|Using'
- Using hashicorp/random v3.9.1 from the shared cache directory
- Using hashicorp/time v0.14.2 from the shared cache directory
$ cat .terraform.lock.hcl
# This file is maintained automatically by "terraform init".
# Manual edits may be lost in future updates.

provider "registry.terraform.io/hashicorp/random" {
  version     = "3.9.1"
  constraints = "~> 3.9"
  hashes = [
    "h1:g40qr7yDmIpaur4SsK5BcOda3HSo1RJ6zHVMqN4EJ+0=",
  ]
}

provider "registry.terraform.io/hashicorp/time" {
  version     = "0.14.2"
  constraints = "~> 0.14"
  hashes = [
    "h1:eQRXh8mZFlUJfzYXKdaYRHRMhiS2cFyCfgP1mjkrtuI=",
  ]
}
```

ロックファイルがなくても、キャッシュが使われた。ただし、ロックファイルには、プロバイダーごとに `h1:` が一つだけ入り、`zh:` は入っていない。`h1:` は、いまのマシンにあるパッケージから計算したチェックサムで、ほかのプラットフォームの分は入らない。ロックファイルを複数のプラットフォームで共有するなら、この設定は使わない。先に `terraform providers lock` で、必要なプラットフォームの分を記録しておく。

この設定でキャッシュのパッケージが使われるのは、ロックファイルにそのプロバイダーの記録がないときだけである。上の例のように、`h1:` が記録されていて、キャッシュのパッケージと一致しないときは、有効にしても取り直しにならず、`init` はエラーで止まる。メッセージには `doesn't match any of the checksums recorded in the dependency lock file` とある。ロックファイルから該当の記録を消すか、キャッシュから一致しないパッケージを消すかして、どちらを正とするかを決める。

## 使うときの注意

- Terraform はキャッシュの中のプロバイダーを削除しない。使わなくなったバージョンは手で消す。
- 同じキャッシュのディレクトリを、複数の `terraform init` が同時に使ったときの動作は、保証されていない。ソースコードのコメントでは「未定義」とされている。並列のジョブが一つのキャッシュを共有する構成は避ける。
- シンボリックリンクを作れない環境では、リンクの代わりに、ファイルがコピーされる。その場合は、作業ディレクトリごとの容量が減らない。
