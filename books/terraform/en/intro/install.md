# Installing `terraform`

Which installation method to choose depends on whether you want a team to keep using the same version or you just want to try Terraform locally. An OS package manager makes it easy to leave updates to the system, and a zip file lets you pick the version yourself. A container image lets you run `terraform` once even in an environment where it is not installed. Whichever method you use, you get the `terraform` from the releases HashiCorp publishes. Only building from source differs, because there you build the executable yourself.

The examples in this book were run on Linux (Ubuntu 24.04) with the 1.17.3 executable installed. The examples below were run exactly as shown and checked. Homebrew, winget, Chocolatey, and Scoop are the exception: we have no environment for them, so we did not run them.

## `apt`

On Debian-based distributions (such as Ubuntu), register the apt repository that HashiCorp distributes and install from it. First fetch the signing key and register the repository.

```console
$ curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg
$ echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list
deb [arch=amd64 signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com noble main
$ sudo apt-get update -qq
```

You can look up the versions you can install with `apt-cache madison`.

```console
$ apt-cache madison terraform | head -n 3
 terraform |   1.17.3-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
 terraform |   1.17.2-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
 terraform |   1.17.1-1 | https://apt.releases.hashicorp.com noble/main amd64 Packages
```

If you do not specify a version, the latest one is installed. When you want a team to use the same version, specify it, as in `terraform=1.17.3-1`.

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

The package depends on `git`, and if `git` is not installed, `apt` installs it together with the package. You can confirm the dependency with `dpkg`.

```console
$ dpkg -s terraform | grep Depends
Depends: git
```

## `dnf`

On RHEL-based distributions (such as Rocky Linux), add the repository definition that HashiCorp also distributes and install from it. The following was run on Rocky Linux 9.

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

The `dnf` package also depends on `git`, so if `git` is not installed, `dnf` installs it together with the package.

## Homebrew

The core Homebrew formulae did not include `terraform` at the time we checked. Install it from the formula in the tap that HashiCorp maintains. The `terraform.rb` in this tap fetches the zip from `releases.hashicorp.com`, and it pointed to 1.17.3.

```console
$ brew tap hashicorp/tap
$ brew install hashicorp/tap/terraform
```

## `mise`

With `mise`, you install `terraform` as `aqua:hashicorp/terraform`.

How to install `mise` itself is described in the `mise` documentation. Here we assume it is already installed.

```console
$ ~/.local/bin/mise use --global terraform@1.17.3
✓ installed 1 tool in 2.0s: terraform@1.17.3
mise ~/.config/mise/config.toml tools: terraform@1.17.3
$ ~/.local/bin/mise exec -- terraform version
Terraform v1.17.3
on linux_amd64
```

If you have set up `mise activate` in your shell, you do not need `mise exec --`, and `terraform version` alone works.

## Other package managers

The main Windows package managers also have a 1.17.3 package. The commands are as follows. We did not run them.

| Package manager | Command |
|---|---|
| winget | `winget install Hashicorp.Terraform` |
| Chocolatey | `choco install terraform` |
| Scoop | `scoop install terraform` |

## Zip file

At `https://releases.hashicorp.com/terraform/<version>/`, there is a zip for each OS and CPU. With the `SHA256SUMS` file in the same place and its signature `SHA256SUMS.sig`, you can check that what you downloaded has not been tampered with.

```console
$ cd zip
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_SHA256SUMS
$ curl -fsSLO https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_SHA256SUMS.sig
$ sha256sum --check --ignore-missing terraform_1.17.3_SHA256SUMS
terraform_1.17.3_linux_amd64.zip: OK
```

You verify that `SHA256SUMS` itself is genuine with the signature. Import HashiCorp's public key and verify the signature.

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

If `Good signature` appears, the signature is valid. The warning `This key is not certified with a trusted signature!` appears because you have not set your keyring to trust this key. You decide whether the signer is HashiCorp by the fingerprint shown (`Primary key fingerprint`). This fingerprint, `C874 011F 0AB4 0511 0D02 1055 3436 5D94 72D7 468F`, is the same as the key that Terraform uses to verify providers marked `signed by HashiCorp`, which is embedded in `internal/getproviders/public_keys.go` in the Terraform source. After verification, unzip the archive and put the executable somewhere on your `PATH`.

```console
$ unzip terraform_1.17.3_linux_amd64.zip
Archive:  terraform_1.17.3_linux_amd64.zip
  inflating: LICENSE.txt
  inflating: terraform
$ ./terraform version
Terraform v1.17.3
on linux_amd64
```

## Docker image

An image named `hashicorp/terraform` is published. Its entrypoint is `terraform`, so you only need to pass the arguments of the command.

```console
$ docker run --rm hashicorp/terraform:1.17.3 version
Terraform v1.17.3
on linux_amd64
```

If you have not yet pulled the image, the pull progress appears the first time only. To run it in the directory that holds your configuration, add `-v "$PWD":/work -w /work` so that the container can see that directory.

## Building from source

To build from source, you need the version of Go that `go.mod` asks for. For 1.17.3 that is Go 1.26.11. Fetch the tag and run `go build`. The `cd terraform &&` at the start of each line is there because each command was run separately from the original directory. If you type them one after another in the same shell, run `cd terraform` once at the start and leave it off after that.

```console
$ git -c advice.detachedHead=false clone -q --depth 1 --branch v1.17.3 https://github.com/hashicorp/terraform
$ cd terraform && go build -o bin/ .
$ cd terraform && ./bin/terraform version
Terraform v1.17.3-dev
on linux_amd64
```

The `-dev` suffix appears because `version.dev` was not set to `no` at build time. To get the same display as the release, specify it with `-ldflags` (described in `BUILDING.md`).

```console
$ cd terraform && go build -ldflags "-w -s -X 'github.com/hashicorp/terraform/version.dev=no'" -o bin/ . && ./bin/terraform version
Terraform v1.17.3
on linux_amd64
```

## How to check the installation

If `terraform version` shows the version and the platform, the installation is done. If you have already selected providers in the working directory, the versions of the selected providers follow.

Install shell completion with `terraform -install-autocomplete`. This command appends a completion line to your shell configuration file.

```console
$ terraform -install-autocomplete
$ grep terraform ~/.bashrc
complete -C /usr/local/bin/terraform terraform
```

From the next time you start your shell, typing `terraform pl` and pressing Tab completes it to `plan`. To remove it, run `terraform -uninstall-autocomplete`.
