# CLI 設定ファイル

Terraform の設定ファイル（`.tf`）は、作るインフラを書く。これに対して、**CLI 設定ファイル**は `terraform` コマンドを実行するマシンの振る舞いを決める。プロバイダーの取得元、プラグインキャッシュ、レジストリの認証情報などである。プロジェクトではなくマシンに属する設定なので、プロジェクトのリポジトリには入れない。

## 場所と読み込み

Terraform は次の場所から CLI 設定ファイルを読む。

| 場所 | 内容 |
|---|---|
| `~/.terraformrc` | CLI 設定ファイル。Windows では `%APPDATA%\terraform.rc` |
| `~/.terraform.d/` の `*.tfrc` と `*.tfrc.json` | 同じ形式のファイル。上のファイルと合わせて読まれる。Windows では `%APPDATA%\terraform.d\` |
| 環境変数 `TF_CLI_CONFIG_FILE` | 読むファイルを、このパスの一つに決める。`~/.terraform.d/` のファイルは読まれなくなる |

どのファイルが読まれたかは、`TF_LOG=debug` を付けると分かる。二つのファイルを置いて試す。

```console
$ mkdir -p /home/alice/.terraform.d
```

```hcl
disable_checkpoint = true
```

```hcl
disable_checkpoint_signature = true
```

```console
$ TF_LOG=debug terraform version 2>&1 | grep -E 'Loading CLI|Not reading' | cut -d' ' -f2-
[INFO]  Loading CLI configuration from /home/alice/.terraformrc
[INFO]  Loading CLI configuration from /home/alice/.terraform.d/extra.tfrc
```

二つとも読まれた。`TF_CLI_CONFIG_FILE` を設定すると、そのファイルだけが読まれる。

```hcl
disable_checkpoint = true
```

```console
$ export TF_CLI_CONFIG_FILE=/home/alice/only.tfrc
$ TF_LOG=debug terraform version 2>&1 | grep -E 'Loading CLI|Not reading' | cut -d' ' -f2-
[INFO]  Loading CLI configuration from /home/alice/only.tfrc
[DEBUG] Not reading CLI config directory because config location is overridden by environment variable
```

`TF_CLI_CONFIG_FILE` に存在しないファイルを指定すると、警告が出る。そのときは、ほかの設定ファイルも読まれないので、ファイルに書いた設定がすべて使われなくなる。

```console
$ export TF_CLI_CONFIG_FILE=/home/alice/typo.tfrc
$ terraform version 2>&1 | head -7
There are some problems with the CLI configuration:
╷
│ Warning: Unable to open CLI configuration file
│
│ The CLI configuration file at "/home/alice/typo.tfrc" does not exist.
╵
```

## 設定できる項目

| 項目 | 働き |
|---|---|
| `plugin_cache_dir` | プロバイダーの共有キャッシュのディレクトリ（[「プラグインキャッシュで `terraform init` を速くする」](../recipes/plugin-cache.md)） |
| `plugin_cache_may_break_dependency_lock_file` | ロックファイルに記録のないプロバイダーに、キャッシュのパッケージをそのまま使う（同上） |
| `provider_installation` | プロバイダーの取得元（この章で見る） |
| `credentials "ホスト名"` | レジストリのトークン（この章で扱う） |
| `credentials_helper "名前"` | トークンを、外部のコマンドから受け取る |
| `disable_checkpoint`、`disable_checkpoint_signature` | バージョン確認の問い合わせを止める、問い合わせに匿名の ID を付けない（[「動作環境」](../intro/requirements.md)） |
| `host "ホスト名"` | レジストリなどのサービスの場所を、手で指定する |

## プロバイダーの取得元を変える

`terraform init` は、既定ではレジストリからプロバイダーを取得する。取得元を変えるには、`provider_installation` ブロックを書く。ブロックの中に、取得方法を並べる。

| 取得方法 | 取得元 |
|---|---|
| `direct` | レジストリから直接取得する |
| `filesystem_mirror` | ローカルのディレクトリ（ミラー）から取得する |
| `network_mirror` | https で配信されるミラーから取得する |
| `dev_overrides` | ローカルでビルドしたプロバイダーを使う（プロバイダーの開発者向け） |

ネットワークに出られない環境や、使えるプロバイダーを管理したい環境では、ミラーを使う。

### ミラーを作る

`terraform providers mirror` は、いまのディレクトリの設定が使うプロバイダーを、ミラーの形で、指定したディレクトリに書き出す。レジストリにつながるマシンで実行して、できたディレクトリを、使う環境へ運ぶ。

```console
$ mkdir -p cli-demo/app
$ cd cli-demo/app
```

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
$ export TF_CLI_CONFIG_FILE=
$ terraform providers mirror /home/alice/mirror
- Mirroring hashicorp/random...
  - Selected v3.9.1 to meet constraints ~> 3.9
  - Downloading package for linux_amd64...
  - Package authenticated: signed by HashiCorp
$ find /home/alice/mirror -type f | sort
/home/alice/mirror/registry.terraform.io/hashicorp/random/3.9.1.json
/home/alice/mirror/registry.terraform.io/hashicorp/random/index.json
/home/alice/mirror/registry.terraform.io/hashicorp/random/terraform-provider-random_3.9.1_linux_amd64.zip
```

プロバイダーの zip ファイルと、JSON ファイルができた。JSON はミラーを `network_mirror` として公開するときの索引で、`filesystem_mirror` としては使われない。

### ミラーから取得する

`filesystem_mirror` に、ミラーのディレクトリを書く。`direct` は書かない。

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror"
  }
}
```

```console
$ cd ..
$ mkdir use-mirror
$ cp app/main.tf use-mirror/
$ cd use-mirror
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
```

ミラーには署名の情報がないので、`signed by HashiCorp` ではなく `unauthenticated` と表示される。パッケージの正しさはロックファイルのチェックサムで確かめられる。ロックファイルのどのチェックサムとも一致しなければ、`init` は止まる。

### ミラーにないプロバイダー

`direct` を書かないと、Terraform はレジストリに問い合わせない。ミラーにないプロバイダーを使う設定では、`init` が失敗する。

```console
$ cd ..
$ mkdir need-time
$ cd need-time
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
$ terraform init -no-color 2>&1 | sed -n '/^Error/,$p'
Error: Failed to query available provider packages

Could not retrieve the list of available versions for provider
hashicorp/time: provider registry.terraform.io/hashicorp/time was not found
in any of the search locations

  - /home/alice/mirror
```

ミラーにないものを、レジストリから取得させるには、ミラーの後ろに `direct` を足す。

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror"
  }
  direct {}
}
```

```console
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
- Installing hashicorp/time v0.14.2...
- Installed hashicorp/time v0.14.2 (signed by HashiCorp)
```

`random` はミラーから、`time` はレジストリから取得された。同じバージョンが複数の取得方法にあるときは、先に書いた取得方法が使われる。`direct` を先に書けば、同じバージョンはレジストリから取得される。一方、取得するバージョンは、すべての取得方法にあるバージョンのなかから、制約に合う最新のものが選ばれる。ミラーにないバージョンのほうが新しければ、ミラーを先に書いても、そのバージョンはレジストリから取得される。

`filesystem_mirror`、`network_mirror`、`direct` には、`include` と `exclude` で、対象のプロバイダーを絞る引数がある。値には `registry.terraform.io/hashicorp/*` のように、`*` が使える。たとえば、`hashicorp` のプロバイダーを、ミラーからだけ取得させるなら、次のように書く。

```hcl
provider_installation {
  filesystem_mirror {
    path    = "/home/alice/mirror"
    include = ["registry.terraform.io/hashicorp/*"]
  }
  direct {
    exclude = ["registry.terraform.io/hashicorp/*"]
  }
}
```

### ミラーからロックファイルを作る

ミラーだけを使う環境では、ロックファイルもミラーから作れる。`terraform providers lock` に、`-fs-mirror` でミラーのディレクトリを渡す。

```console
$ cd ..
$ mkdir offline-lock
$ cp app/main.tf offline-lock/
$ cd offline-lock
$ terraform providers lock -no-color -fs-mirror=/home/alice/mirror -platform=linux_amd64 | grep -E 'Retrieved|Success'
- Retrieved hashicorp/random 3.9.1 for linux_amd64 (unauthenticated)
Success! Terraform has updated the lock file.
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
```

ミラーから作ったロックファイルには、`h1:` のチェックサムだけが入り、`zh:` は入らない。

### 別のプラットフォームのミラー

`terraform providers mirror` が集めるのは、実行したマシンのプラットフォーム向けのパッケージだけである。開発に使う Mac で作ったミラーを、Linux の CI で使うような場合は、`-platform` で、使うプラットフォームをすべて指定する。指定を忘れると、使う環境のパッケージがなくて、`init` が失敗する。

```console
$ cd ../app
$ terraform providers mirror -platform=linux_arm64 -platform=darwin_arm64 /home/alice/mirror-arm | grep Downloading
  - Downloading package for linux_arm64...
  - Downloading package for darwin_arm64...
```

```hcl
provider_installation {
  filesystem_mirror {
    path = "/home/alice/mirror-arm"
  }
}
```

```console
$ cd ..
$ mkdir wrong-platform
$ cp app/main.tf wrong-platform/
$ cd wrong-platform
$ terraform init -no-color 2>&1 | sed -n '/^Error/,$p'
Error: Incompatible provider version

Provider registry.terraform.io/hashicorp/random v3.9.1 does not have a
package available for your current platform, linux_amd64.

Provider releases are separate from Terraform CLI releases, so not all
providers are available for all platforms. Other versions of this provider
may have different platforms supported.
```

この例を実行した環境は `linux_amd64` である。ミラーには `linux_arm64` と `darwin_arm64` の分しかないので、失敗した。

### 設定を書かずに使える場所

`provider_installation` を書かなければ、Terraform は決まったディレクトリをミラーとして先に探す。そのプロバイダーがどのディレクトリにもなければ、レジストリから取得する。ディレクトリに一つでもバージョンがあれば、レジストリには問い合わせないので、制約に合うバージョンがないと、`init` は失敗する。Linux では作業ディレクトリの `terraform.d/plugins`、`~/.terraform.d/plugins`、`~/.local/share/terraform/plugins`、`/usr/local/share/terraform/plugins`、`/usr/share/terraform/plugins` の順に探す。ディレクトリの中は、`terraform providers mirror` が書き出した形と同じにする。

設定ファイルを消して、ミラーを `~/.terraform.d/plugins` に置いてみる。

```console
$ rm /home/alice/.terraformrc
$ cp -r /home/alice/mirror /home/alice/.terraform.d/plugins
$ cd ..
$ mkdir implied
$ cp app/main.tf implied/
$ cd implied
$ terraform init -no-color | grep -E 'Installing|Installed'
- Installing hashicorp/random v3.9.1...
- Installed hashicorp/random v3.9.1 (unauthenticated)
```

設定を書かなくても、ミラーから取得された。

### ほかの取得方法

`network_mirror` は、https で配信されるミラーから取得する。`url` に、ミラーの URL を書く。`http` の URL は使えず、`the mirror must be at an https: URL` というエラーになる。`terraform providers mirror` が書き出したディレクトリを、静的なファイルサーバーで公開すれば、ネットワークミラーになる。本書では動かしていない。

```hcl
provider_installation {
  network_mirror {
    url = "https://mirror.example.com/providers/"
  }
}
```

`dev_overrides` は、プロバイダーを開発する人が、ローカルでビルドした結果を使うための設定である。バージョンの制約もチェックサムの検査も飛ばして、指定したディレクトリのプロバイダーを使う。`init`、`validate`、`plan`、`apply`、`destroy` などを実行すると、`Provider development overrides are in effect` という警告が出る。`version` や `fmt` では出ない。ほかの取得方法より前に書く。リリースされたプロバイダーの配布には、ミラーを使う。

## 認証情報

プライベートなレジストリのプロバイダーやモジュールを使うときは、レジストリのホスト名ごとに、トークンを渡す。渡し方は主に三つある。本書では動かしていない。レジストリとアカウントが要るためである。

| 渡し方 | 書き方 |
|---|---|
| CLI 設定ファイル | `credentials "registry.example.com" { token = "..." }` |
| 環境変数 | `TF_TOKEN_registry_example_com`。ホスト名の `.` を `_` に、`-` を `__` に置き換える |
| `terraform login ホスト名` | レジストリが対応していれば、トークンを取得する。`credentials_helper` を設定していなければ、`~/.terraform.d/credentials.tfrc.json` に保存する。`terraform logout` で消す |

設定ファイルに書いたトークンは、平文で残る。ファイルの権限に気をつけて、リポジトリには入れない。
