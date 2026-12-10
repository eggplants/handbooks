# パスワードを忘れたとき

ARTEX のアカウントは一つしかない。ユーザー名は `ARTEX` に固定で、ログイン画面に、パスワードを忘れたときのリンクはない。メールで再発行する仕組みもない。パスワードを失ったら、データベースの中のハッシュを、自分で書き換えることになる。リポジトリには、そのためのスクリプトがある。

```console
$ ./reset-password.sh -m docker -c pg --exec docker -U artex -d artex8 -p 'lab-password-4' -y
· 배포 모드: docker
· 대상: 컨테이너 pg 안 psql -U artex -d artex8(exec=docker)
✓ ARTEX 관리자 비밀번호를 재설정했습니다. 사용자 이름 ARTEX + 새 비밀번호로 로그인하세요(서비스를 재시작할 필요가 없습니다).
  기존에 발급된 로그인 세션(토큰)은 몇 초 안에 모두 무효화됩니다. 계정이 선점·유출된 뒤의 복구라면 커스텀 도구·MCP·LLM·알림 설정도 함께 점검하세요.
```

データベース名の `artex8` はこの実験のために、別に作ったデータベースである。出力は韓国語である。「配備のモード: docker」「対象: コンテナ `pg` の中の `psql`」「ARTEX の管理者のパスワードを再設定した。ユーザー名 `ARTEX` と新しいパスワードでログインする（サービスの再起動は要らない）」「発行済みのログインのセッション（トークン）は、数秒で、すべて無効になる。アカウントが乗っ取られた、あるいは漏れたあとの復旧なら、カスタムツール、MCP、LLM、通知の設定も点検する」という意味である。

## 覚えているとき

現在のパスワードを覚えているなら、サイドバーの下の、ARTEX のユーザーのメニューにある「Change password」を使う。ダイアログには現在のパスワードと、新しいパスワードを二回入れる。API は `POST /api/auth/change-password` で、本文は `old_password` と `new_password` である。新しいパスワードは 8 文字以上、72 バイト以下にする（bcrypt の上限）。

```console
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"nope-nope","new_password":"lab-password-3"}'
{"error":"The current password is incorrect"}
 [401]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"lab-password-2","new_password":"short"}'
{"error":"The password must be at least 8 characters"}
 [400]
$ curl -s -w ' [%{http_code}]\n' -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    http://127.0.0.1:8787/api/auth/change-password -d '{"old_password":"lab-password-2","new_password":"lab-password-3"}'
{"ok":true,"token":"<新しいトークン>"}
 [200]
```

現在のパスワードが違うと、失敗として数えられ、ログインの制限（[「アクセスの制限: バインドアドレスと CORS」](network.md)）に近づく。成功すると、応答に、この操作をした人のための新しいトークンが入る。

ダイアログの説明文には「パスワードを変えたあとも、発行済みのログインのトークンは、期限が切れるまで有効である」と書かれている。実際は、逆である。トークンの署名の鍵は `jwt.key` と、パスワードのハッシュを組み合わせて作られる。パスワードが変わると、鍵が変わるので、変更の前に発行されたトークンは、すべて使えなくなる。変更の直前に取ったトークンは、変更のあとの最初の呼び出しで、`401` になった。

```console
$ curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks
401
```

README の「First-run protection」の節にも、パスワードを変えると、すべてのセッションが終わると書かれている。

## 忘れたとき

忘れたときは、リポジトリの `reset-password.sh` を使う。スクリプトはリリースの zip には入っていない。リポジトリを `git clone` するか、リリースのタグのファイルを取る。

実行すると、新しいパスワードを二回聞いて（`-p` で渡すこともできるが、パスワードがプロセスの一覧とシェルの履歴に残る）、確認し、データベースに書く。ハッシュは ARTEX ではなく、PostgreSQL の拡張 `pgcrypto` がデータベースの中で作る。形式は bcrypt で、ARTEX のログインの検証と互換である。パスワードは環境変数と `psql` の `\getenv` で渡し、プロセスの引数には現れない。

| 選ぶもの | 指定 |
|---|---|
| データベースが Docker のコンテナ | `-m docker`。コンテナの中で `psql` を動かす。コンテナ名を `-c`、`compose`（`docker compose exec`）か `docker`（`docker exec`）を `--exec`、ユーザーとデータベースを `-U` と `-d` で渡す。省くと、`.env` の `POSTGRES_*` を読む |
| データベースにホストから届く | `-m local`。ホストの `psql` を使う。接続は `--dsn`、または `ARTEX_PG_DSN`、または `config.json` の `database` から読む |
| 確認を省く | `-y` |
| どちらも指定しない | 接続の指定や `ARTEX_PG_DSN`、`config.json` があれば `local`、`docker-compose.yml` があって `docker` が使えれば `docker` と、スクリプトが判定する |

本書の検証環境は `pg` というコンテナだったので、上の例のとおり、`-m docker` で、実行した。実行のあと、サービスの再起動は要らなかった。変更の前に発行されたトークンは、数秒だけ通り続け、その後は使えなくなった。その時間はパスワードのハッシュを読み込むキャッシュの 2 秒である。

```console
$ for i in $(seq 0 14); do c=$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $OLD_TOKEN" http://127.0.0.1:8787/api/tasks); printf "t+${i}s=$c "; [ "$c" = 401 ] && break; sleep 1; done; echo
t+0s=200 t+1s=200 t+2s=401
```

元のパスワードではログインできず、新しいパスワードで、ログインできた。

```console
$ curl -s -X POST -H 'Content-Type: application/json' http://127.0.0.1:8787/api/auth/login \
    -d '{"username":"ARTEX","password":"lab-password-3"}'
{"error":"Incorrect username or password"}
$ curl -s -X POST -H 'Content-Type: application/json' http://127.0.0.1:8787/api/auth/login \
    -d '{"username":"ARTEX","password":"lab-password-4"}' | jq -c '{ok: (.token != null)}'
{"ok":true}
```

ホストから `-m local` で動かす手順は、本書では試していない。

### スクリプトを使えないとき

スクリプトが手元になければ、同じ書き換えを、SQL で行う。スクリプトが実行する文と同じである。パスワードがコマンドラインの引数に残らないよう、SQL をファイルに書き、標準入力から渡す。

```console
$ cat reset.sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;
INSERT INTO settings(key, value)
VALUES ('auth.password_hash', crypt('lab-password-5', gen_salt('bf', 10)))
ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = now();
$ docker exec -i pg psql -U artex -d artex8 -v ON_ERROR_STOP=1 < reset.sql
NOTICE:  extension "pgcrypto" already exists, skipping
CREATE EXTENSION
INSERT 0 1
$ rm reset.sql
```

検証環境ではこの SQL でも、新しいパスワードでログインでき、前のパスワードは通らなくなった。ファイルには、パスワードが平文で入るので、実行したら、すぐに消す。そのあと、画面の「Change password」で、もう一度、新しい値に変えると、ファイルに書いた値は、使われなくなる。

## 乗っ取りを疑うとき

パスワードを忘れたのではなく、誰かに知られたと疑うときは、書き換えたあとに、設定を点検する。ARTEX はログインした人に、コードを実行させる口を、いくつも持っている。

| 見るもの | 理由 |
|---|---|
| カスタムツール（`auto` が `create_custom_tool` で作ったものを含む） | `command` と `script` のツールは、ARTEX のコンテナの中で動く。試し実行では、ユーザーは `root` だった（[「Skills、MCP、Tools: 道具を足す」](../extend/skills-mcp-tools.md)） |
| MCP のサーバー | `stdio` の MCP は、命令を、ARTEX のサーバーの中で、そのまま実行する |
| 通知のチャンネル | 所見が、知らない宛先に流れていないか（[「Notifications: 結果を外へ知らせる」](../extend/notify.md)） |
| LLM のプロファイル | `base_url` が、知らない中継に向いていないか。会話の中身が、そこへ出ていく（[「LLM プロファイル: モデルごとの接続」](../llm/profiles.md)） |
| グローバルプロキシ、Web 検索のプロキシ | 通信の出口が、書き換えられていないか（[「System settings: 全体の既定値」](../system/settings.md)） |
| Intercept rules と、Asset blocking | 傍受や、除外の規則が、緩められていないか（[「Intercept rules: ツールの実行を止めて確かめる」](../safety/intercept-rules.md)） |
| Workspace | 知らないファイルが置かれていないか。`traffic/_ca/mitmproxy-ca.pem` が、持ち出されていないか（[「Workspace: 作業ファイルを扱う」](../system/workspace.md)） |

認証情報が漏れたと考えるなら、LLM の API キーと、MCP や通知に入れた秘密も、発行元で作り直す。データベースの中に平文で入っている鍵は、すでに読まれていれば、パスワードを変えても、守れない。

## 知っておくこと

- アカウントはユーザー名 `ARTEX` の一つだけである。パスワードは 8 文字以上、72 バイト以下にする。
- パスワードを変えると、変更の前に発行されたトークンは、すべて無効になる。ダイアログの説明文は逆のことを書いている。
- 忘れたときは、`reset-password.sh` で、データベースのハッシュを書き換える。再起動は要らない。古いトークンが通るのは、数秒である。
- スクリプトはリリースの zip には入らない。同じ書き換えは SQL で行える。
- 乗っ取りを疑うなら、カスタムツール、MCP、通知、LLM、プロキシ、規則を点検する。
