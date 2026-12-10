# Workspace: work with the working files

A short note about the target needed to be placed inside ARTEX's container. Before typing `docker cp`, "Workspace" under "Features" in the sidebar was opened. There, ARTEX's data directory appeared as a list of folders, as it is.

![The Workspace page. At the top left is the Workspace heading, and at the top right are the New folder, Upload, and refresh buttons. The table lists the folders .delete-staging, .tools, archives, evidence, notes, sessions, tasks, traffic, and transcripts, and each row has a trash button at its right end](../images/screen-workspace.png)

This screen is a file-management screen for the data directory (`/app/data` in Docker). You can do six things: view, edit, create folders, download, upload, and delete. What you can see from the task screens is only what ARTEX has organized and shown. Here you can read, as they are on disk, the files that the agents actually wrote.

## What is in the root

Directly under the root, the contents divide into three groups by who writes them.

![A figure that divides what is directly under the data directory into what the agents write (tasks, sessions), what ARTEX records (transcripts, traffic, evidence), and what ARTEX manages (archives, drafts, .tools, .delete-staging)](../images/data-dir.svg)

| Directory | Contents |
|---|---|
| `tasks/<task>/` | A working place per task. A worker writes intermediate products such as scripts, payloads, and the bodies of fetched responses into `i<intent number>/`, one per intent. The prompt tells it to write here rather than in `/tmp`. Long tool output is moved to `cmd-output/` in the working place. Chat attachments go into `uploads/` |
| `sessions/<conv>/` | A working place per Chat conversation. Attachments go into `uploads/` |
| `transcripts/` | Records of the agents' exchanges: `exp<N>-planner.jsonl`, `exp<N>-worker-i<intent number>.jsonl`, `exp<N>-main.jsonl`, and the Chat's `conv-<N>.jsonl`. The `<N>` of a task's record is the task's `exploration_id` (in the verification environment, it was the same as the task number) |
| `traffic/` | Traffic records. `_index/index.sqlite` holds the index and bodies up to 256 KiB. Bodies larger than that are placed at `_blobs/sha256/<first 2 digits>/<hash>.bin`, with duplicates removed by hash. `_ca/` holds the recording CA's certificate and private key |
| `evidence/` | Copies of traffic tied to findings. They are placed at `blobs/<first 2 digits>/<hash>.bin` |
| `archives/tasks/` | A set of archived tasks: `task-<task number>-<archive number>.tar.zst` |
| `noa/` | Created only when the experimental "noa context compression" is on. It keeps the raw compression output in a directory per session ID, directly under the data directory and apart from the tasks' working places |
| `drafts/` | Files attached in the "New task" dialog. Before the task gets a number, they are placed in a directory whose ID the dialog decides. That path is appended to the task's description, so the files are read from here even after the task is created |
| `.tools/` | Temporary files written each time a `script` custom tool runs and removed when it ends. It is created under the run's working directory, and it is directly under the root only when that working directory is the root (for example, `POST /api/tools/custom/test`) |
| `.delete-staging/` | A place where the working files and records are moved temporarily while a task is being deleted. It becomes empty when the deletion finishes |

`drafts/` appears only when you have used an attachment in the dialog. That is why it was not visible in the root on the first screen. `.tools/` and `.delete-staging/` begin with a dot, but they do appear on the screen.

The worker's prompt contains an instruction about where to put intermediate products, so the contents of a working place are mostly files that the model wrote. The model in the verification environment is a stub and does not run commands. `tasks/41/i223/` was only a directory, and it was empty. With a real model, the fetched responses and the scripts written for investigation line up here (according to the prompt in the source; this book did not check it).

## What you can do on the screen

| Operation | What it does |
|---|---|
| The breadcrumb at the top | Click to go back to that level |
| A name in the table | For a folder, go inside. For a file, a file panel opens on the right |
| New folder | Enter a folder name to create it. It is created under the level you are in |
| Upload | Choose files and put them in the level you are in. You can choose several at once. If the same name exists, it is overwritten without confirmation |
| The refresh button at the top right | Reloads the table. What other screens or agents wrote is not reflected automatically |
| Download at the right end of a row (files only) | Downloads to the browser |
| The trash at the right end of a row | Deletes after the browser's confirmation dialog. A folder is deleted with its contents |

The table lists folders first, each group in name order (case-insensitive). The size is shown only for files, and for folders it is "—".

Press a file's name, and a panel opens on the right.

![The file panel. At the top are notes/hello.txt and the size 63 B, and the body edit field holds two lines of text. At the bottom are the Synced indicator and the Download and Save buttons](../images/screen-workspace-file.png)

The edit field can be rewritten on the spot. When you rewrite it, the indicator at the bottom left changes from "Synced" to "Unsaved changes", and "Save" can be pressed. When you save, a "Saved" notification appears.

The panel shows contents for UTF-8 text files up to 2 MiB. A file that exceeds that size, or that contains NUL bytes or bytes that are not valid UTF-8, shows "This is a binary file, so online preview and editing aren't supported." or "The file is too large to preview or edit online.", and only the "Download file" button remains.

## Is it visible to the agents?

A file placed in the Workspace is on the same file system as ARTEX. When this was checked with a trial run of a custom tool, the working directory was `/app/data`, and the placed file could be read as it was by its relative path.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/tools/custom/test \
    -d '{"kind":"command","exec":{"command":"pwd; ls -d notes; cat notes/hello.txt","timeout_ms":5000},"params":{}}'
{"is_error":false,"output":"/app/data\nnotes\nNotes for the lab target.\nacme-shop answers GET and HEAD only.\n"}
```

According to a comment in the source, an agent's working directory is the per-task `tasks/<task>/` (for a worker, `i<intent number>/` under it). When you want an agent to read a file, write its absolute path (`/app/data/notes/hello.txt`) in the instruction. This suits handing over a wordlist, or a memo that lists the scope.

The "New task" dialog and the Chat input box also have an attachment button. An attachment is sent not to the Workspace's `upload` but to `/api/chat/upload`. The place where it is kept is decided by `scope`, and the response carries an absolute path (`abs`) to hand to the agent. According to a comment in the source, the dialog appends that path to the task's description, and the agent opens the file with Read or Bash, relying on the path.

```console
$ printf 'target: http://acme-shop:8080/\nscope: top page only\n' > scope.txt
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt \
    'http://127.0.0.1:8787/api/chat/upload?scope=staging&id=d1-lab'
{"attachments":[{"name":"scope.txt","path":"uploads/scope.txt","size":52,"abs":"/app/data/drafts/d1-lab/uploads/scope.txt"}]}
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt \
    'http://127.0.0.1:8787/api/chat/upload?scope=task&id=41'
{"attachments":[{"name":"scope.txt","path":"uploads/scope.txt","size":52,"abs":"/app/data/tasks/41/uploads/scope.txt"}]}
```

`scope` is one of three: `staging` (`drafts/<id>/uploads/`), `task` (`tasks/<id>/uploads/`), and `session` (`sessions/<id>/uploads/`). One upload is up to 128 MiB, and any other `scope` value is refused. This book did not check, with an instruction that has an attachment, that a real model actually opens the file.

## Operate through the API

Every operation on the screen calls an API under `/api/workspace/`. `path` is a path relative to the root, and the root itself is the empty string.

| Route | What it does |
|---|---|
| `GET /api/workspace/list?path=` | A list of a folder. `{path, entries[]}`. Each row has `name`, `path`, `dir`, `size`, and `mtime` (Unix milliseconds) |
| `GET /api/workspace/read?path=` | The contents of a file. `{path, size, binary, content}` |
| `POST /api/workspace/write` | Writes text with `{path, content}`. It overwrites, too. Intermediate folders are created if missing |
| `POST /api/workspace/mkdir` | Creates a folder with `{path}`. It succeeds even if the folder already exists |
| `DELETE /api/workspace/delete?path=` | Deletes a file or a tree of folders |
| `GET /api/workspace/download?path=` | Returns a file as an attachment |
| `POST /api/workspace/upload?path=<dir>` | Puts the multipart `file` fields (several allowed) into a folder |

Write, list, and read. Even if `notes/` does not exist, `write` creates it.

```console
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/workspace/write \
    -d '{"path":"notes/hello.txt","content":"Notes for the lab target.\nacme-shop answers GET and HEAD only.\n"}'
{"ok":true,"path":"notes/hello.txt"}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/list?path=notes'
{"entries":[{"name":"hello.txt","path":"notes/hello.txt","dir":false,"size":63,"mtime":1796858239598}],"path":"notes"}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=notes/hello.txt'
{"binary":false,"content":"Notes for the lab target.\nacme-shop answers GET and HEAD only.\n","path":"notes/hello.txt","size":63}
```

Upload and download work as follows. For a file of 3,000,000 bytes, `read` does not return the contents, and it carries `too_large`.

```console
$ head -c 3000000 /dev/zero > big.bin
$ printf 'target: http://acme-shop:8080/\nscope: top page only\n' > scope.txt
$ curl -s -X POST -H "Authorization: Bearer $TOKEN" -F file=@scope.txt -F file=@big.bin \
    'http://127.0.0.1:8787/api/workspace/upload?path=notes'
{"uploaded":2}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/list?path=notes' \
    | jq -c '.entries[] | {name, dir, size}'
{"name":"big.bin","dir":false,"size":3000000}
{"name":"hello.txt","dir":false,"size":63}
{"name":"scope.txt","dir":false,"size":52}
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=notes/big.bin'
{"binary":true,"path":"notes/big.bin","size":3000000,"too_large":true}
$ curl -s -D - -o /dev/null -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/workspace/download?path=notes/scope.txt' | tr -d '\r' \
    | grep -iE '^(content-type|content-disposition|content-length)'
Content-Disposition: attachment; filename="scope.txt"; filename*=UTF-8''scope.txt
Content-Length: 52
Content-Type: text/plain; charset=utf-8
```

The size that can be read is up to 2 MiB. An upload is up to 512 MiB per request, and of a file's name, the path part is discarded and only the last name is used.

You cannot get out of the root by the way you write a path. If you try to go up with `..`, you are pushed back to directly under the root. `../../etc/passwd` is treated not as the container's `/etc/passwd` but as `/app/data/etc/passwd`, and since that does not exist, it is not found. The root itself cannot be deleted. This check works on the path string and does not look at where a symbolic link inside the root points. Whether a link can be used to get out was not tried in this book. The error sentences came back in English, following the output language (the default is `en`).

```console
$ curl -s -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/read?path=../../etc/passwd'
{"error":"The file does not exist"}
$ curl -s -X DELETE -H "Authorization: Bearer $TOKEN" 'http://127.0.0.1:8787/api/workspace/delete?path='
{"error":"The workspace root directory cannot be deleted"}
```

The folders and files are created by ARTEX's process. In the verification environment's container, the owner was `root`, folders were 755, and files were 644.

## Cautions

Anyone who is logged in can read, write, and delete the entire data directory. It includes the traffic records and the recording CA's private key. `traffic/_ca/mitmproxy-ca.pem` could be downloaded as it was, from the screen and from the API. The following output shows only the lines that mark the start of the private key and of the certificate.

```console
$ curl -s -H "Authorization: Bearer $TOKEN" \
    'http://127.0.0.1:8787/api/workspace/download?path=traffic/_ca/mitmproxy-ca.pem' | grep 'BEGIN'
-----BEGIN PRIVATE KEY-----
-----BEGIN CERTIFICATE-----
```

- Traffic records are kept without hiding credentials ([Traffic: record traffic as evidence](../results/traffic.md)). `traffic/_index/index.sqlite` holds the recorded headers and bodies up to 256 KiB. Limit the people who can log in to those you trust, and do not expose ARTEX's screen to a wide network ([Restricting access: bind address and CORS](../ops/network.md)).
- The signing key for login tokens, `jwt.key`, is outside the data directory, so it cannot be read from this screen. `path=../jwt.key` was refused with `The file does not exist`.
- Deleting cannot be undone. There is no trash. The confirmation dialog is just the browser's standard one, shown once.
- What happens when you rewrite or delete here the directories that ARTEX itself uses (`traffic/`, `evidence/`, `transcripts/`, `archives/`) was not checked. Delete tasks with "Delete" or "Archive" in the list, and delete traffic with "Purge all" in Traffic ([Pause, resume, delete, and archive](../tasks/control.md)).
- Uploading a file with the same name overwrites it without confirmation.
- Folders can be neither uploaded nor downloaded; only files can. There is also no way to select several rows in the table, no search, and no renaming.
- The screen does not show files whose path is outside the data directory. The files that should be included in a backup, and the procedure, are explained in [Data and backups](../ops/backup.md).
