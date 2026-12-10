# Locking and `terraform force-unlock`

What happens if two people run `terraform apply` against the same state at the same time? Each plans from the old state and writes their own result. The state written later overwrites the state written first. The records of one side's resources are lost, and the state no longer matches the real resources.

**Locking** prevents this. If the backend supports locking, `plan`, `apply`, `destroy`, and commands that rewrite the state take the lock before they run and release it when they finish. Other runs cannot start until the lock is released.

## When another run arrives at a locked state

Let's try what happens when you run another `terraform` against a state that an `apply` is currently using. We keep `apply` running for 20 seconds with a `time_sleep` resource and run `plan` in the meantime.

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

Suppose `terraform apply` is already running in another terminal.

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

`Lock Info` in the message is information about the run that holds the lock.

| Item | Meaning |
|---|---|
| `ID` | The ID of the lock. Used by `force-unlock` |
| `Path` | The state that is locked (can be empty, depending on the backend) |
| `Operation` | The operation in progress |
| `Who` | The person and host running it |
| `Version` | The Terraform version being run |
| `Created` | The time the lock was taken |
| `Info` | Supplementary information (empty in this example) |

With `-lock-timeout`, Terraform waits for the lock to be released for the time you specify. If it is still not released after the wait, you get the same error.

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

When the running `apply` finishes, the lock is released and the next run can proceed. With `-lock=false`, you can run without taking the lock, but nothing stops the run even if it collides with another run. Use it only when you want to run a `plan`, which does not rewrite the state, while you are investigating who holds the lock.

## When a lock is left behind

A lock is released when the run ends. However, if the `terraform` process is killed or the network drops, the lock can remain unreleased. Because of the leftover lock, the next run can never start. Release such a lock by force with `terraform force-unlock`.

To reproduce this situation locally, we need a backend that keeps the lock outside the process. The lock of the `local` backend is held by the OS, so it is released when the process is killed. The `http` backend leaves reading and writing the state, and taking and releasing the lock, to an HTTP server. Here, for the experiment, we write a small server that implements only reading and writing the state, and the lock. The `http` backend uses the lock only when `lock_address` and `unlock_address` are written.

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

    def do_GET(self):  # return the state
        if self.path in states:
            self.reply(200, states[self.path])
        else:
            self.reply(404)

    def do_POST(self):  # store the state
        states[self.path.split("?")[0]] = self.body()
        self.reply(200)

    def do_LOCK(self):  # take the lock (if it is held, return the owner's information)
        info = self.body()
        if self.path in locks:
            self.reply(423, locks[self.path])
        else:
            locks[self.path] = info
            self.reply(200)

    def do_UNLOCK(self):  # release the lock
        locks.pop(self.path, None)
        self.reply(200)


HTTPServer(("127.0.0.1", 28081), Handler).serve_forever()
```

This server keeps the state and the locks in memory. When `LOCK` arrives for a location that is already locked, it returns the status code 423 and the information about the lock's owner. `terraform` displays this information as `Lock Info`. A run that holds the lock appends `?ID=` and the lock ID to the path when it sends the state, so `do_POST` drops that part before saving the state.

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

Run `apply` and kill the `terraform` process partway through.

The process is gone, but the lock remains on the server. The next run is stopped.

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

Use the ID shown in the error to release the lock by force. `force-unlock` asks for confirmation (with `-force`, it skips the confirmation).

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

The lock has been released, so `plan` proceeds.

```console
$ terraform plan -no-color | grep -E '^Plan:'
Plan: 1 to add, 0 to change, 0 to destroy.
```

Use `force-unlock` only after you have confirmed that the process holding the lock is really gone. If you release the lock of an `apply` that is still running, two runs rewrite the state at the same time, and the very mismatch the lock was meant to prevent occurs. Look at `Who` and `Created` in the lock and check with the owner.
