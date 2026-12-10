# 既存の Compose ディレクトリを取り込む

Arcane を入れる前から、ホストの `~/stacks/blog` のようなディレクトリで `docker compose up -d` していたスタックがある。Arcane に載せ替えるために、起動し直す必要はない。ディレクトリをプロジェクトの置き場所に置くと、Arcane が見つけて、プロジェクトとして扱いはじめる。ここでは置き場所の中で起動したスタックで確かめた。`~/stacks/blog` から移した場合は、動かして確かめていない。

## ディレクトリを置いて確かめる

プロジェクトの置き場所は[「Arcane の導入」](../intro/install.md)で決めた `ARCANE_PROJECTS_DIRECTORY` のディレクトリである。その下に、Compose ファイルを含むディレクトリを置く。ここでは `legacy2` を作り、Arcane を通さずに、`docker compose` で起動する。

```console
$ mkdir ~/arcane/projects/legacy2
$ cd ~/arcane/projects/legacy2
$ printf 'services:\n  cache:\n    image: redis:alpine\n' > compose.yaml
$ docker compose up -d
 Container legacy2-cache-1 Creating
 Container legacy2-cache-1 Created
 Container legacy2-cache-1 Starting
 Container legacy2-cache-1 Started
```

数秒待って Projects の画面を開くと、`legacy2` が一覧に加わっていて、状態は「Running」になっている。Arcane に対して、何も操作していない。

![Arcane を通さずに起動した legacy2 が、Running のプロジェクトとして一覧に出ている](../images/screen-projects-existing.png)

Arcane はプロジェクトの置き場所を監視していて、新しいディレクトリが現れると、数秒で一覧に加える。状態はコンテナに付いている Compose のラベル（`com.docker.compose.project`）から決める。コンテナの側は作り直さないので、動いていたサービスは止まらない。

## プロジェクトとして見つかる条件

Arcane がプロジェクトとして扱うのは、次の条件を満たすディレクトリである。

- 次の名前のどれかで Compose ファイルがある: `compose.yaml`、`compose.yml`、`docker-compose.yaml`、`docker-compose.yml`、`podman-compose.yaml`、`podman-compose.yml`
- プロジェクトの置き場所から数えて、深さが 3 までに収まっている。`team/app` や `a/b/c` は見つかり、`a/b/c/d` は見つからなかった。この深さは設定 `projectScanMaxDepth`（既定は `3`。画面での名前は確かめていない）で変えられる
- シンボリックリンクのディレクトリは、既定では見つからない。扱うには、設定 `followProjectSymlinks` を有効にする（動かして確かめていない）

プロジェクト名はディレクトリの名前になる。大文字を含む名前が小文字になるかは、確かめていない。`team/app` と `other/app` のように、同じ名前のディレクトリが別の場所にあると、名前だけでは区別できない。このときは、CLI などでプロジェクトの ID を指定する。

## ディレクトリを消したとき

ディレクトリをディスクから消すと、Arcane はそのプロジェクトを一覧から外す。ただし、動いているコンテナは止まらない。

```console
$ cd ~
$ rm -rf ~/arcane/projects/legacy2
$ docker ps --format '{{.Names}}'
legacy2-cache-1
shop-web-1
shop-cache-1
hook
s3
arcane
dex
wiki-web-1
gitea
registry
```

一度に多くのディレクトリが消えたときは、様子が違う。1 回の調べで、同じ置き場所のプロジェクトを 2 つ以上、しかも候補の半分を超える数を外すことになると、Arcane は何も外さず、警告のログを書く（ソースで確かめた。動かして確かめたのは、3 つ全部を消した場合）。置き場所のボリュームのマウントを忘れたときや、パスの対応を間違えたときに、プロジェクトの一覧が空になる事故を防ぐ仕組みである。実際に、3 つのプロジェクトのディレクトリを同時に消したところ、3 つとも一覧に残り、次の警告が出た。

```text
skipping project cleanup: this reconcile would delete most projects in a single pass, which usually means the projects directory is empty, unmounted, or mis-mapped; preserving DB records
```

ディレクトリが先に消えたプロジェクトは、画面の「Destroy」で消そうとすると、ファイルを消せずに失敗する。このときは、CLI の `arcane-cli projects destroy <名前> --remove-files=false` で、Arcane の記録だけを消せるはずだが、動かして確かめていない。
