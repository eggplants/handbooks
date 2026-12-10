# `terraform` の導入

チームで同じバージョンを使い続けたいのか、手元で試したいだけなのかで、選ぶ導入方法は変わる。OS のパッケージマネージャーは更新を任せやすく、zip ファイルはバージョンを自分で選べる。コンテナのイメージは `terraform` を入れていない環境でも一度だけ動かせる。どの方法で入れても、HashiCorp が公開するリリースの `terraform` が手に入る。ソースからのビルドだけは、自分で実行ファイルを作る点が違う。

本書の実行例は 1.17.3 の実行ファイルを入れた Linux（Ubuntu 24.04）で動かした。以下の例はそのとおりに実行して確かめたものである。ただし Homebrew、winget、Chocolatey、Scoop は、手元に環境がないため実行していない。

## `apt`

Debian 系のディストリビューション（Ubuntu など）では、HashiCorp が配布する apt のリポジトリを登録して入れる。まず署名の鍵を取得し、リポジトリを登録する。

```console
$ curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
$ echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
deb [arch=amd64 signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com noble main
$ sudo apt-get update -qq
```

入れられるバージョンは `apt-cache madison` で調べられる。

```console
$ apt-cache madison terraform | head -n 3
 terraform |   1.17.3-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
 terraform |   1.17.2-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
 terraform |   1.17.1-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
```

バージョンを指定しないと最新のバージョンが入る。チームでバージョンを揃えたいときは、`terraform=1.17.3-1` のように指定して入れる。

```console
$ sudo apt-get install -y terraform=1.17.3-1
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following NEW packages will be installed:
  terraform
0 upgraded, 1 newly installed, 0 to remove and 11 not upgraded.
Need to get 37.7 MB of archives.
After this operation, 130 MB of additional disk space will be used.
Get:1 https://apt.releases.hashicorp.com noble/main amd64 terraform amd64 1.17.3-1 [37.7 MB]
Fetched 37.7 MB in 1s (58.8 MB/s)
debconf: delaying package configuration, since apt-utils is not installed
Selecting previously unselected package terraform.
(Reading database ... 9712 files and directories currently installed.)
Preparing to unpack .../terraform_1.17.3-1_amd64.deb ...
Unpacking terraform (1.17.3-1) ...
Setting up terraform (1.17.3-1) ...
$ terraform version
Terraform v1.17.3
on linux_amd64
```

パッケージは `git` に依存していて、`git` が入っていなければ `apt` が一緒に入れる。依存は `dpkg` で確かめられる。

```console
$ dpkg -s terraform | grep Depends
Depends: git
```

## `dnf`

RHEL 系のディストリビューション（Rocky Linux など）では、同じく HashiCorp が配布するリポジトリの定義を追加して入れる。次は Rocky Linux 9 で実行した。

```console
$ sudo dnf config-manager --add-repo https://rpm.releases.hashicorp.com/RHEL/hashicorp.repo
Adding repo from: https://rpm.releases.hashicorp.com/RHEL/hashicorp.repo
$ sudo dnf install -y -q terraform-1.17.3
Importing GPG key 0xCA026560:
 Userid     : "HashiCorp Security (HashiCorp Package Signing) <security+packaging@hashicorp.com>"
 Fingerprint: D55C 0D1A C78A 8D81 26CB 631C FC9C A96A CA02 6560
 From       : https://rpm.releases.hashicorp.com/gpg

Installed:
  git-2.52.1-1.el9_9.x86_64
  git-core-2.52.1-1.el9_9.x86_64
  git-core-doc-2.52.1-1.el9_9.noarch
  groff-base-1.22.4-10.el9.0.1.x86_64
  libcbor-0.7.0-5.el9.x86_64
  libedit-3.1-39.20210216cvs.el9.x86_64
  libfido2-1.13.0-2.el9.x86_64
  ncurses-6.2-12.20210508.el9.x86_64
  openssh-9.9p1-17.el9_9.rocky.0.1.x86_64
  openssh-clients-9.9p1-17.el9_9.rocky.0.1.x86_64
  perl-AutoLoader-5.74-484.el9_8.noarch
  perl-B-1.80-484.el9_8.x86_64
  perl-Carp-1.50-460.el9.0.1.noarch
  perl-Class-Struct-0.66-484.el9_8.noarch
  perl-Data-Dumper-2.174-462.el9.x86_64
  perl-Digest-1.19-4.el9.0.1.noarch
  perl-Digest-MD5-2.58-4.el9.x86_64
  perl-DynaLoader-1.47-484.el9_8.x86_64
  perl-Encode-4:3.08-462.el9.x86_64
  perl-Errno-1.30-484.el9_8.x86_64
  perl-Error-1:0.17029-7.el9.0.1.noarch
  perl-Exporter-5.74-461.el9.noarch
  perl-Fcntl-1.13-484.el9_8.x86_64
  perl-File-Basename-2.85-484.el9_8.noarch
  perl-File-Path-2.18-4.el9.noarch
  perl-File-Temp-1:0.231.100-4.el9.noarch
  perl-File-stat-1.09-484.el9_8.noarch
  perl-FileHandle-2.03-484.el9_8.noarch
  perl-Getopt-Long-1:2.52-4.el9.noarch
  perl-Getopt-Std-1.12-484.el9_8.noarch
  perl-Git-2.52.1-1.el9_9.noarch
  perl-HTTP-Tiny-0.076-462.el9.noarch
  perl-IO-1.43-484.el9_8.x86_64
  perl-IO-Socket-IP-0.41-5.el9.noarch
  perl-IO-Socket-SSL-2.073-2.el9.noarch
  perl-IPC-Open3-1.21-484.el9_8.noarch
  perl-MIME-Base64-3.16-4.el9.x86_64
  perl-Mozilla-CA-20200520-6.el9.noarch
  perl-NDBM_File-1.15-484.el9_8.x86_64
  perl-Net-SSLeay-1.94-4.el9.x86_64
  perl-POSIX-1.94-484.el9_8.x86_64
  perl-PathTools-3.78-461.el9.x86_64
  perl-Pod-Escapes-1:1.07-460.el9.0.1.noarch
  perl-Pod-Perldoc-3.28.01-461.el9.noarch
  perl-Pod-Simple-1:3.42-4.el9.noarch
  perl-Pod-Usage-4:2.01-4.el9.noarch
  perl-Scalar-List-Utils-4:1.56-462.el9.x86_64
  perl-SelectSaver-1.02-484.el9_8.noarch
  perl-Socket-4:2.031-4.el9.x86_64
  perl-Storable-1:3.21-460.el9.x86_64
  perl-Symbol-1.08-484.el9_8.noarch
  perl-Term-ANSIColor-5.01-461.el9.0.1.noarch
  perl-Term-Cap-1.17-460.el9.0.1.noarch
  perl-TermReadKey-2.38-11.el9.x86_64
  perl-Text-ParseWords-3.30-460.el9.noarch
  perl-Text-Tabs+Wrap-2013.0523-460.el9.0.1.noarch
  perl-Time-Local-2:1.300-7.el9.noarch
  perl-URI-5.09-4.el9_9.noarch
  perl-Unicode-Normalize-1.27-461.el9.x86_64
  perl-base-2.27-484.el9_8.noarch
  perl-constant-1.33-461.el9.0.1.noarch
  perl-if-0.60.800-484.el9_8.noarch
  perl-interpreter-4:5.32.1-484.el9_8.x86_64
  perl-lib-0.65-484.el9_8.x86_64
  perl-libnet-3.13-4.el9.noarch
  perl-libs-4:5.32.1-484.el9_8.x86_64
  perl-mro-1.23-484.el9_8.x86_64
  perl-overload-1.31-484.el9_8.noarch
  perl-overloading-0.02-484.el9_8.noarch
  perl-parent-1:0.238-460.el9.noarch
  perl-podlators-1:4.14-460.el9.0.1.noarch
  perl-subs-1.03-484.el9_8.noarch
  perl-vars-1.05-484.el9_8.noarch
  terraform-1.17.3-1.x86_64
$ terraform version
Terraform v1.17.3
on linux_amd64
$ rpm -q --requires terraform | head -n 1
git
```

`dnf` のパッケージも `git` に依存するので、`git` が入っていなければ、`dnf` が一緒に入れる。

## Homebrew

Homebrew 本体の formula には、確かめた時点で `terraform` がなかった。HashiCorp が管理する tap の formula から入れる。この tap の `terraform.rb` は `releases.hashicorp.com` の zip を取得する定義で、1.17.3 を指していた。

```console
$ brew tap hashicorp/tap
$ brew install hashicorp/tap/terraform
```

## `mise`

`mise` では、`terraform` を `aqua:hashicorp/terraform` として入れる。

`mise` 本体の入れ方は `mise` の文書にある。ここでは入れてあるものとする。

```console
$ ~/.local/bin/mise use --global terraform@1.17.3
✓ installed 1 tool in 2.0s: terraform@1.17.3
mise ~/.config/mise/config.toml tools: terraform@1.17.3
$ ~/.local/bin/mise exec -- terraform version
Terraform v1.17.3
on linux_amd64
```

シェルに `mise activate` を設定してあれば、`mise exec --` は要らず、`terraform version` だけで動く。

## そのほかのパッケージマネージャー

Windows の主なパッケージマネージャーにも、1.17.3 のパッケージがある。コマンドは次のとおりで、実行はしていない。

| パッケージマネージャー | コマンド |
|---|---|
| winget | `winget install Hashicorp.Terraform` |
| Chocolatey | `choco install terraform` |
| Scoop | `scoop install terraform` |

## zip ファイル

`https://releases.hashicorp.com/terraform/<バージョン>/` に、OS と CPU ごとの zip が置かれている。同じ場所の `SHA256SUMS` と、その署名 `SHA256SUMS.sig` を使うと、ダウンロードしたものが改ざんされていないかを確かめられる。

```console
$ cd zip
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_SHA256SUMS
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_SHA256SUMS.sig
$ sha256sum --check --ignore-missing terraform_1.17.3_SHA256SUMS
terraform_1.17.3_linux_amd64.zip: OK
```

`SHA256SUMS` 自体が正しいことは、署名で確かめる。HashiCorp の公開鍵を取り込み、署名を検証する。

```console
$ curl -fsSL https://www.hashicorp.com/.well-known/pgp-key.txt | gpg --import
gpg: directory '/home/alice/.gnupg' created
gpg: keybox '/home/alice/.gnupg/pubring.kbx' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: key 34365D9472D7468F: public key "HashiCorp Security (hashicorp.com/security) <security@hashicorp.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
$ gpg --verify terraform_1.17.3_SHA256SUMS.sig terraform_1.17.3_SHA256SUMS
gpg: Signature made Wed Dec  2 13:18:39 2026 UTC
gpg:                using RSA key 374EC75B485913604A831CC7C820C6D5CD27AB87
gpg: Good signature from "HashiCorp Security (hashicorp.com/security) <security@hashicorp.com>" [unknown]
gpg: WARNING: This key is not certified with a trusted signature!
gpg:          There is no indication that the signature belongs to the owner.
Primary key fingerprint: C874 011F 0AB4 0511 0D02  1055 3436 5D94 72D7 468F
     Subkey fingerprint: 374E C75B 4859 1360 4A83  1CC7 C820 C6D5 CD27 AB87
```

`Good signature` が出れば署名は正しい。`This key is not certified with a trusted signature!` という警告は手元の鍵束でこの鍵を信頼すると設定していないために出る。署名者が HashiCorp かどうかは、表示された指紋（`Primary key fingerprint`）で判断する。この指紋 `C874 011F 0AB4 0511 0D02 1055 3436 5D94 72D7 468F` は Terraform のソースの `internal/getproviders/public_keys.go` に埋め込まれた、`signed by HashiCorp` のプロバイダーを検証するための鍵と同じである。検証が済んだら、zip を展開して、実行ファイルを `PATH` の通った場所に置く。

```console
$ unzip terraform_1.17.3_linux_amd64.zip
Archive:  terraform_1.17.3_linux_amd64.zip
  inflating: LICENSE.txt
  inflating: terraform
$ ./terraform version
Terraform v1.17.3
on linux_amd64
```

## Docker イメージ

`hashicorp/terraform` というイメージが公開されていて、エントリーポイントが `terraform` なので、コマンドの引数だけを渡せばよい。

```console
$ docker run --rm hashicorp/terraform:1.17.3 version
Terraform v1.17.3
on linux_amd64
```

イメージをまだ取得していなければ、初回だけ取得の進捗が出る。設定を置いたディレクトリで動かすには、`-v "$PWD":/work -w /work` を足して、ディレクトリをコンテナに見せる。

## ソースからのビルド

ソースから作るには、`go.mod` が求めるバージョンの Go が要る。1.17.3 では Go 1.26.11 である。タグを取得して、`go build` する。各行の `cd terraform &&` は、コマンドごとに元のディレクトリから実行したための書き方である。同じシェルに続けて入力するときは、最初に一度 `cd terraform` すれば、以降は省ける。

```console
$ git -c advice.detachedHead=false clone -q --depth 1 --branch v1.17.3 https://github.com/hashicorp/terraform
$ cd terraform && go build -o bin/ .
$ cd terraform && ./bin/terraform version
Terraform v1.17.3-dev
on linux_amd64
```

`-dev` が付くのは、ビルドのときに `version.dev` を `no` にしなかったためである。リリースと同じ表示にするには、`-ldflags` で指定する（`BUILDING.md` に書かれている）。

```console
$ cd terraform && go build -ldflags "-w -s -X 'github.com/hashicorp/terraform/version.dev=no'" -o bin/ . && ./bin/terraform version
Terraform v1.17.3
on linux_amd64
```

## 入ったことの確かめ方

`terraform version` がバージョンと実行環境を表示すれば、導入は済んでいる。作業ディレクトリでプロバイダーを選んだあとなら、選んだプロバイダーのバージョンも続けて表示される。

シェルの補完は `terraform -install-autocomplete` で入れる。このコマンドはシェルの設定ファイルに補完の行を書き足す。

```console
$ terraform -install-autocomplete
$ grep terraform ~/.bashrc
complete -C /usr/local/bin/terraform terraform
```

次にシェルを起動したときから、`terraform pl` と打って Tab を押せば `plan` に補完される。外すときは `terraform -uninstall-autocomplete` を実行する。
