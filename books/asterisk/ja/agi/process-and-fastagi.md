# プロセスと FastAGI

プロセス型の AGI から始める。

## プロセス型 AGI

スクリプトは `/var/lib/asterisk/agi-bin` に置く。通話が始まると、Asterisk は、まず、通話の情報（環境変数のようなもの）を、`項目: 値` の行で、標準入力へ送り、空行で終える。そのあと、スクリプトが標準出力に書く命令を読み、結果（`200 result=...`）を返す。

```python
#!/usr/bin/env python3
import sys

env = {}
while True:
    line = sys.stdin.readline().strip()
    if not line:
        break
    key, _, value = line.partition(": ")
    env[key] = value

def command(text):
    sys.stdout.write(text + "\n")
    sys.stdout.flush()
    return sys.stdin.readline().strip()

command("ANSWER")
command("VERBOSE \"agi: caller=%s exten=%s\" 1" % (env["agi_callerid"], env["agi_extension"]))
command("STREAM FILE hello-world \"\"")
command("SET VARIABLE AGI_RESULT done")
command("HANGUP")
```

スクリプトは、`asterisk` ユーザーが実行できる必要がある。

```console
$ chmod 755 /var/lib/asterisk/agi-bin/hello.agi
$ chown asterisk:asterisk /var/lib/asterisk/agi-bin/hello.agi
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 960,1,AGI(hello.agi)
 same => n,NoOp(AGI_RESULT=${AGI_RESULT} AGISTATUS=${AGISTATUS})
 same => n,Hangup()
```

`AGI(スクリプト名)` で呼ぶ。スクリプトが `SET VARIABLE` した値は、ダイヤルプランの `${AGI_RESULT}` で読める。`${AGISTATUS}` は、スクリプトの終わり方（`SUCCESS`、`FAILURE`、`HANGUP`）である。

CLI の `agi set debug on` を実行すると、Asterisk とスクリプトのやり取りが、ログに出る。

```console
$ bash -c "grep -E 'AGI (Tx|Rx)' /var/log/asterisk/full | sed 's/.*AGI //' | grep -v agi_threadid | sed -n '1,3p;17,29p' | cut -c1-110"
Tx >> agi_request: hello.agi
Tx >> agi_channel: PJSIP/alice-00000000
Tx >> agi_language: en
Tx >> agi_priority: 1
Tx >> agi_enhanced: 0.0
Tx >> agi_accountcode:
Tx >>
Rx << ANSWER
Tx >> 200 result=0
Rx << VERBOSE "agi: caller=alice exten=960" 1
Tx >> 200 result=1
Rx << STREAM FILE hello-world ""
Tx >> 200 result=0 endpos=11234
Rx << SET VARIABLE AGI_RESULT done
Tx >> 200 result=1
Rx << HANGUP
```

`Tx >>` が Asterisk からスクリプトへ、`Rx <<` がスクリプトから Asterisk への送信である。最初に `agi_` で始まる通話の情報（`agi_channel`、`agi_callerid`、`agi_extension` など）が送られ、空行のあと、スクリプトが命令（`ANSWER`、`VERBOSE`、`STREAM FILE`、`SET VARIABLE`、`HANGUP`）を送るたびに、`200 result=...` が返っている。

**スクリプトは標準出力に、命令以外の文字を出さない。** 診断のための表示は標準エラー（`sys.stderr`）に出す。標準出力へ余計な行を出すと、Asterisk が、それを命令と読んで、通話が混乱する。

## FastAGI: TCP で待ち受ける

通話のたびに、スクリプトを起動すると、通話が多いときに負荷が高い。FastAGI はスクリプトを、あらかじめ起動しておく TCP のサーバーにする。やり取りの内容はプロセス型と同じである。

```python
# /usr/local/bin/fastagi.py
import socketserver

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        env = {}
        for raw in self.rfile:
            line = raw.decode().strip()
            if not line:
                break
            key, _, value = line.partition(": ")
            env[key] = value

        def command(text):
            self.wfile.write((text + "\n").encode())
            return self.rfile.readline().decode().strip()

        command("ANSWER")
        command("VERBOSE \"fastagi: request=%s caller=%s\" 1"
                % (env["agi_network_script"], env["agi_callerid"]))
        command("STREAM FILE hello-world \"\"")
        command("SET VARIABLE AGI_RESULT fast-done")
        command("HANGUP")

class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True

Server(("127.0.0.1", 4573), Handler).serve_forever()
```

Asterisk は `AGI(agi://ホスト:ポート/名前)` で、サーバーへ接続する。ポートは慣例で 4573 である。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 961,1,AGI(agi://127.0.0.1:4573/hello)
 same => n,NoOp(AGI_RESULT=${AGI_RESULT} AGISTATUS=${AGISTATUS})
 same => n,Hangup()
```

```console
$ ss -ltn 'sport = :4573'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      5          127.0.0.1:4573      0.0.0.0:*
$ bash -c "grep -E 'res_agi|NoOp' /var/log/asterisk/full | sed 's/.*Executing //; s/.*res_agi.c: //' | cut -c1-120"
agi://127.0.0.1:4573/hello: fastagi: request=hello caller=alice
<PJSIP/alice-00000001> Playing 'hello-world.ulaw' (escape_digits=) (sample_offset 0) (language 'en')
<PJSIP/alice-00000001>AGI Script agi://127.0.0.1:4573/hello completed, returning 4
```

`/hello` の部分は `agi_network_script` として、サーバーに伝わる。サーバーはこの名前で、処理を切り替えられる（`/balance`、`/lookup` など、一つのサーバーで、複数の処理を持てる）。

## 気をつけること

- AGI の中の処理が遅いと、その通話は、止まって待つ。データベースへの問い合わせに、タイムアウトを付ける。
- スクリプトに渡る値は、かけてきた人が決められる。`agi_callerid`、`agi_calleridname` や、`GET DATA` で入力した桁を、シェルのコマンドや SQL に、そのまま渡さない（[「ダイヤルプランの落とし穴」](../security/dialplan.md)）。
- **FastAGI は、認証がない。** `127.0.0.1` で待ち受けるか、PBX だけからの接続を許す。ネットワークに開くと、誰でも、サーバーに接続して、通話の処理を呼び出せる。
- AGI の命令（`STREAM FILE`、`GET DATA`、`SAY NUMBER` など）の一覧は、CLI の `agi show commands` で出る。

通話の全体を、ダイヤルプランを使わずに制御したいなら、ARI がより適している（[「ARI」](../ari/README.md)）。
