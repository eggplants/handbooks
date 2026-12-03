# `mise dot track`: その場で履歴を取る

設定ファイルを Git で管理しようとすると、最初に、ファイルをリポジトリに移してリンクを張る、という作業がある。追跡はその作業を飛ばす。ファイルはいまの場所に置いたままで、mise が内容の移り変わりを記録する。

## ファイルを追跡する

```console
$ mise dot track ~/.bashrc
mise history: saved baseline checkpoint 1
mise dotfiles: tracking ~/.bashrc (1 file, 35 B; declared in ~/.config/mise/config.toml)
mise history: edits are saved when you run `mise dot save` (or `mise dot watch --once`; a file tracked with `--no-autosave` needs `mise dot save <path>`); to save them automatically, add a `[bootstrap.services.mise-history]` table with `builtin = "history-watch"` to your global config and run `mise bootstrap`
```

`mise dot track` は二つのことをした。一つは、いまの内容を最初のチェックポイント（checkpoint 1）として保存したこと。もう一つは、グローバル設定に、このファイルを追跡するという宣言を書いたことである。

```console
$ cat ~/.config/mise/config.toml
[dotfiles]
"~/.bashrc" = { mode = "track" }
```

チェックポイントは追跡しているファイルの、ある時点の内容である。保存先は `~/.local/state/mise/history/repo.git` という Git リポジトリで、`~/.bashrc` 自体は何も変わっていない。

三行めの長いメッセージは、編集を保存する方法が二つあることを知らせている。自分で `mise dot save` を実行するか、ファイルを見張って自動で保存するサービスを入れるかである。まず前者を試す。

## 編集して保存する

エイリアスを一つ足す。

```console
$ echo "alias gs='git status'" >> ~/.bashrc
```

`mise dot status` は、追跡の状態をまとめて表示する。

```console
$ mise dot status
✓ 1 entry up to date (`--verbose` lists them)

Tracking
  ✓ 1 entry · 1 file
  ✓ 1 checkpoint · latest 1 (baseline, 2026-12-03 21:29): tracked ~/.bashrc
  ⚠ unsaved changes: 1 path(s) since the latest checkpoint (~/.bashrc); `mise dot history diff` shows them

Repository
  none (`mise dot origin set <url>` synchronizes committed history).
  Local history: ~/.local/state/mise/history/repo.git

Automatic capture
  manual: edits are saved when you run `mise dot save` (or `mise dot watch --once`; a file tracked with `--no-autosave` needs `mise dot save <path>`); to save them automatically, add a `[bootstrap.services.mise-history]` table with `builtin = "history-watch"` to your global config and run `mise bootstrap`.

Next steps
  → mise dot save
```

`Tracking` の三行めが、最後のチェックポイントのあとに `~/.bashrc` が変わったことを知らせている。末尾の `Next steps` には、次に実行するコマンドが出る。そのとおりに保存する。

```console
$ mise dot save
mise history: saved checkpoint 2: edited ~/.bashrc
$ mise dot history
2  2026-12-03 21:29  save      edited ~/.bashrc   1
1  2026-12-03 21:29  baseline  tracked ~/.bashrc  1
```

`mise dot history` の列は左から、チェックポイントの番号、日時、種類、説明、変わったファイルの数である。

## 前のバージョンと比べる

もう一度編集する。今度は変数の名前を打ち間違えた。

```console
$ echo 'export EDITRO=nvim' >> ~/.bashrc
$ mise dot save
mise history: saved checkpoint 3: edited ~/.bashrc
```

`mise dot history diff` にチェックポイントの番号を渡すと、そのチェックポイントで何が変わったかが分かる。`--patch` を付けると、差分の本文が出る。

```console
$ mise dot history diff 3 --patch
diff --git a/home/.bashrc b/home/.bashrc
index 2490b88..018b73e 100644
--- a/home/.bashrc
+++ b/home/.bashrc
@@ -1,3 +1,4 @@
 export EDITOR=vim
 alias ll='ls -l'
 alias gs='git status'
+export EDITRO=nvim
```

パスが `home/.bashrc` になっているのは、履歴のリポジトリの中で、ホームディレクトリのファイルが `home/` の下に置かれているためである。

番号を渡さない `mise dot history diff` は最後のチェックポイントと、いまのファイルを比べる。保存する前に、何を変えたかを確かめるのに使える。

## `mise dot rollback`: 前のバージョンに戻す

打ち間違いを、前のバージョンに戻して取り消す。

```console
$ mise dot rollback --yes ~/.bashrc
~/.bashrc  write  a file 018b73e  a file 2490b88
mise history: rolled back ~/.bashrc to checkpoint 2; recorded as checkpoint 5, with checkpoint 4 holding the state before it
$ cat ~/.bashrc
export EDITOR=vim
alias ll='ls -l'
alias gs='git status'
```

戻す先を指定しなければ、いまの内容と違う、いちばん新しい保存済みのバージョンが選ばれる。ここでは checkpoint 2 である。端末で実行すれば、変更の内容が表示されて確認を求められる。`--yes` は、その確認を省く。戻す先を選ぶときは、`--to 2` のようにチェックポイントの番号を渡す。

ロールバックは、履歴を巻き戻すのではなく、新しいチェックポイントを足す。

```console
$ mise dot history
5  2026-12-03 21:29  rollback         rollback: rolled back ~/.bashrc to checkpoint 2  1
4  2026-12-03 21:29  rollback-before  before rollback                                  -
3  2026-12-03 21:29  save             edited ~/.bashrc                                 1
2  2026-12-03 21:29  save             edited ~/.bashrc                                 1
1  2026-12-03 21:29  baseline         tracked ~/.bashrc                                1
```

checkpoint 4 はロールバックの直前の状態である。mise はファイルを書き換える前に、必ずその時点の内容を保存する。保存していない編集があるときにロールバックしても、その編集は checkpoint 4 に残る。

## `mise dot undo`: 直前の操作を取り消す

ロールバックそのものを取り消したいときは、`mise dot undo` を使う。

```console
$ mise dot undo --yes
~/.bashrc  write  a file 2490b88  a file 018b73e
mise history: undid rollback 5 (~/.bashrc); recorded as checkpoint 7, with checkpoint 6 holding the state before it
$ tail -1 ~/.bashrc
export EDITRO=nvim
```

打ち間違いのある状態に戻った。`mise dot undo` が取り消せるのは、ロールバックだけではない。あとの節で出てくる `mise dot apply` や `mise bootstrap` が追跡中のファイルに行った変更も、同じように取り消せる。

このあとの説明のために、もう一度 checkpoint 2 に戻しておく。

```console
$ mise dot rollback --yes --to 2 ~/.bashrc
~/.bashrc  write  a file 018b73e  a file 2490b88
mise history: rolled back ~/.bashrc to checkpoint 2; recorded as checkpoint 9, with checkpoint 8 holding the state before it
```

## 自動で保存する

編集のたびに `mise dot save` を実行するのは、忘れやすい。ウォッチャーと呼ばれるサービスを入れると、追跡しているファイルが変わるたびに、自動でチェックポイントが保存される。グローバル設定に次を足す。

```toml
[bootstrap.services.mise-history]
builtin = "history-watch"
```

そして、サービスを導入する。

```console
$ mise bootstrap services apply
```

ウォッチャーは root の権限なしに、ユーザーのサービスとして動く。Linux では systemd のユーザーユニット、macOS では LaunchAgent、Windows ではタスクスケジューラのタスクになる。動いているかどうかは `mise dot status` の `Automatic capture` の欄で分かる。

本書の実行例は systemd のないコンテナで動かしているので、ウォッチャーを入れずに `mise dot save` を使っている。サービスにせず、端末で `mise dot watch` を実行しておくこともできる。

## ディレクトリを追跡する

`mise dot track` にはディレクトリも渡せる（`mise dot track ~/.config/nvim`）。その下のファイルがまとめて追跡される。先に `--dry-run` を付けて、何が対象になるかを確かめるとよい。プラグイン、キャッシュ、アプリケーションの状態は、たいてい履歴に入れる必要がない。

次のファイルは追跡しているディレクトリの中にあっても、自動で対象から外される。

- `id_ed25519`、`*.pem`、`*token*` のように、名前が認証情報らしいファイル
- 自分の `.git` を持つディレクトリ（入れ子の Git リポジトリ）
- 名前が `.local.toml` で終わるファイル

**`mise dot track` は、その場で内容を保存する。** 秘密の値が書かれたファイルを誤って追跡すると、その値はもうチェックポイントに入っている。`mise dot untrack` で追跡をやめても、過去のチェックポイントは消えない。消すには `mise dot history purge` を使い、漏れた可能性のある認証情報は作り直す。

## 追跡をやめる

追跡をやめるには、`mise dot untrack ~/.bashrc` を実行する。グローバル設定から宣言が消える。ファイルはそのまま残り、過去のチェックポイントも残る。この章では追跡を続けたまま先へ進む。
