# ロックと `terraform force-unlock`

二人が同時に、同じ状態に対して `terraform apply` を実行したら、どうなるか。それぞれが古い状態を元に計画を立て、それぞれの結果を書き込む。あとから書いた状態が先に書いた状態を、上書きしてしまう。リソースの記録が片方だけ失われ、実際のリソースと状態が食い違う。

これを防ぐのが、**ロック**である。バックエンドがロックに対応していれば、`plan`、`apply`、`destroy`、状態を書き換えるコマンドは、実行の前にロックを取り、終わったら解放する。ほかの実行は、ロックが開くまで、始められない。

## ロックされた状態に別の実行が来たとき

`apply` が実行中の状態に対して、別の `terraform` を実行すると、どうなるかを試す。`time_sleep` リソースで、`apply` を 20 秒続けて、そのあいだに `plan` を実行する。

```console
$ mkdir lock-local
$ cd lock-local
```

```hcl
terraform {
  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "wait" {
  create_duration = "20s"
}
```

別の端末で、`terraform apply` が、すでに実行中だとする。

```console
$ terraform plan
╷
│ Error: Error acquiring the state lock
│
│ Error message: resource temporarily unavailable
│ Lock Info:
│   ID:        f466a29c-beae-128a-a73f-cd660f161279
│   Path:      terraform.tfstate
│   Operation: OperationTypeApply
│   Who:       alice@tfbook
│   Version:   1.17.3
│   Created:   2026-12-10 01:13:22.430340394 +0000 UTC
│   Info:
│
│
│ Terraform acquires a state lock to protect the state from being written
│ by multiple users at the same time. Please resolve the issue above and try
│ again. For most commands, you can disable locking with the "-lock=false"
│ flag, but this is not recommended.
╵
```

メッセージの `Lock Info` はロックを持っている実行の情報である。

| 項目 | 意味 |
|---|---|
| `ID` | ロックの ID。`force-unlock` で使う |
| `Path` | ロックしている状態（バックエンドによっては空） |
| `Operation` | 実行中の操作 |
| `Who` | 実行している人とホスト |
| `Version` | 実行している Terraform のバージョン |
| `Created` | ロックを取った時刻 |
| `Info` | 補足の情報（この例では空） |

`-lock-timeout` を付けると、ロックが開くのを、指定した時間だけ待つ。待っても開かなければ、同じエラーになる。

```console
$ terraform plan -lock-timeout=3s
Acquiring state lock. This may take a few moments...
╷
│ Error: Error acquiring the state lock
│
│ Error message: resource temporarily unavailable
│ Lock Info:
│   ID:        f466a29c-beae-128a-a73f-cd660f161279
│   Path:      terraform.tfstate
│   Operation: OperationTypeApply
│   Who:       alice@tfbook
│   Version:   1.17.3
│   Created:   2026-12-10 01:13:22.430340394 +0000 UTC
│   Info:
│
│
│ Terraform acquires a state lock to protect the state from being written
│ by multiple users at the same time. Please resolve the issue above and try
│ again. For most commands, you can disable locking with the "-lock=false"
│ flag, but this is not recommended.
╵
```

実行中の `apply` が終われば、ロックは解放され、次の実行が進める。`-lock=false` を付けると、ロックを取らずに実行できるが、ほかの実行と衝突しても止まらない。使うのは、状態を書き換えない `plan` だけを、ロックの持ち主を調べながら実行したいときに限る。

## ロックが残ってしまったとき

ロックは、実行が終わるときに解放される。しかし、`terraform` のプロセスが強制終了されたり、ネットワークが切れたりすると、ロックが解放されないまま残ることがある。残ったロックのせいで、次の実行が永久に始められない。このロックは `terraform force-unlock` で、強制的に解放する。

この状況を、手元で再現するために、ロックを、プロセスの外に持つバックエンドが要る。`local` バックエンドのロックは、OS が持つので、プロセスが強制終了されれば解放される。`http` バックエンドは状態の読み書きと、ロックの取得と解放を、HTTP のサーバーに任せる。ここでは、試験のために、状態の読み書きとロックだけを実装した、小さなサーバーを書く。`http` バックエンドがロックを使うのは、`lock_address` と `unlock_address` を書いたときだけである。

```python
from http.server import BaseHTTPRequestHandler, HTTPServer

states, locks = {}, {}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body=b""):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        return self.rfile.read(int(self.headers.get("Content-Length", 0)))

    def do_GET(self):  # 状態を返す
        if self.path in states:
            self.reply(200, states[self.path])
        else:
            self.reply(404)

    def do_POST(self):  # 状態を保存する
        states[self.path.split("?")[0]] = self.body()
        self.reply(200)

    def do_LOCK(self):  # ロックを取る。取れなければ、持ち主の情報を返す
        info = self.body()
        if self.path in locks:
            self.reply(423, locks[self.path])
        else:
            locks[self.path] = info
            self.reply(200)

    def do_UNLOCK(self):  # ロックを解放する
        locks.pop(self.path, None)
        self.reply(200)


HTTPServer(("127.0.0.1", 28081), Handler).serve_forever()
```

このサーバーはメモリの中に、状態とロックを持つ。`LOCK` が、すでにロックされた場所に来たら、状態コード 423 と、ロックの持ち主の情報を返す。`terraform` は、この情報を、`Lock Info` として表示する。ロックを持つ実行は、状態を送るときに、パスの後ろに `?ID=` とロックの ID を付けるので、`do_POST` は、その部分を落としてから、状態を保存する。

```console
$ mkdir ../lock-http
$ cd ../lock-http
```

```hcl
terraform {
  backend "http" {
    address        = "http://127.0.0.1:28081/state"
    lock_address   = "http://127.0.0.1:28081/lock"
    unlock_address = "http://127.0.0.1:28081/lock"
  }

  required_providers {
    time = {
      source  = "hashicorp/time"
      version = "~> 0.14"
    }
  }
}

resource "time_sleep" "wait" {
  create_duration = "60s"
}
```

`apply` を実行して、途中で、`terraform` のプロセスを強制終了する。

プロセスは消えたが、ロックはサーバーに残っている。次の実行は止められる。

```console
$ terraform plan -no-color

Error: Error acquiring the state lock

Error message: HTTP remote state already locked:
ID=8638e648-36b8-1798-04b3-da531c859f88
Lock Info:
  ID:        8638e648-36b8-1798-04b3-da531c859f88
  Path:
  Operation: OperationTypeApply
  Who:       alice@tfbook
  Version:   1.17.3
  Created:   2026-12-10 01:13:45.124762123 +0000 UTC
  Info:


Terraform acquires a state lock to protect the state from being written
by multiple users at the same time. Please resolve the issue above and try
again. For most commands, you can disable locking with the "-lock=false"
flag, but this is not recommended.
```

エラーに表示されている ID を使って、ロックを強制的に解放する。`force-unlock` は、確認を求める（`-force` を付けると、確認を省く）。

```console
$ terraform force-unlock 8638e648-36b8-1798-04b3-da531c859f88
Do you really want to force-unlock?
  Terraform will remove the lock on the remote state.
  This will allow local Terraform commands to modify this state, even though it
  may still be in use. Only 'yes' will be accepted to confirm.

  Enter a value: yes

Terraform state has been successfully unlocked!

The state has been unlocked, and Terraform commands should now be able to
obtain a new lock on the remote state.
```

ロックが解放されたので、`plan` が進む。

```console
$ terraform plan -no-color | grep -E '^Plan:'
Plan: 1 to add, 0 to change, 0 to destroy.
```

`force-unlock` は、ロックを持つプロセスが本当にいなくなったことを確かめてから使う。実行中の `apply` のロックを解放すると、二つの実行が、同時に状態を書き換え、ロックが防ぐはずだった状態の食い違いが起きる。ロックの `Who`、`Created` を見て、持ち主に確認する。
