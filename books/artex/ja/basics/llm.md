# LLM: モデルへの接続を登録する

LLM の接続が一つもない ARTEX でタスクを作ると、タスクは `created` のまま動かない。ログには `[engine] no LLM provider configured — engine idle until set via /api/llm or env` と出る。エージェントの判断はすべて LLM に頼っているので、エンジンはモデルが決まるまで待ち続ける。

接続を登録する方法は二つある。起動のときに環境変数で渡す方法と、画面でプロファイルを作る方法である。

## 環境変数で渡す

サーバーを自動で立てるときは、環境変数が手軽である。

| 環境変数 | 内容 |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic の API キー。あれば `anthropic` 形式になる |
| `OPENAI_API_KEY` | OpenAI の API キー。`ANTHROPIC_API_KEY` がなくて、こちらがあれば `openai` 形式になる |
| `ARTEX_LLM_PROVIDER` | 形式を決める。`anthropic`、`openai`、`openai-responses` のどれか |
| `ARTEX_LLM_MODEL` | モデルの名前。空なら、形式ごとの既定（`anthropic` は `claude-opus-4-8`、`openai` は `gpt-4o`、`openai-responses` は `gpt-5`）になる |
| `ARTEX_LLM_BASE_URL` | エンドポイント。OpenAI 互換の別のサービスや、手元のモデルに向けるときに使う |
| `ARTEX_LLM_PROXY` | LLM への通信だけを通すプロキシ。`http`、`https`、`socks5` が使える。空なら直接つなぎ、`HTTPS_PROXY` のような標準の環境変数は見ない |
| `ARTEX_LLM_STREAM` | `false` にすると、ストリーミングを使わない |

キーそのものを `docker run` の引数に書くと、シェルの履歴に残る。値を省いて `-e ANTHROPIC_API_KEY` と書くと、シェルの環境変数がそのまま渡る。

```console
$ docker run -d --name artex --network artex-net -p 127.0.0.1:8787:8787 \
    -e ARTEX_PG_DSN='postgres://artex:change-me@pg:5432/artex?sslmode=disable' \
    -e ANTHROPIC_API_KEY \
    -v "$PWD/data:/app/data" artex:0.3.15-global.1
```

本書の実行例では実在のモデルの代わりに、決まった台本で答えるスタブを `http://llm:9000/v1` に置いて、`ARTEX_LLM_PROVIDER=openai`、`ARTEX_LLM_BASE_URL=http://llm:9000/v1`、`ARTEX_LLM_MODEL=stub-model`、`OPENAI_API_KEY`（偽の値）、`ARTEX_LLM_STREAM=false` で渡した。スタブはストリーミングに答えないので、`ARTEX_LLM_STREAM=false` が要る。

環境変数で渡した設定は画面の LLM のページにはプロファイルとして出ない。「No model profiles yet」と表示される。この状態でも、エージェントは環境変数の設定で動く。

## 画面で登録する

サイドバーの[「LLM」](../llm/README.md)を開き、右上の「New」を押すと、「New model profile」のシートが開く。

![LLM のページ。stub-primary と stub-broken の二つのプロファイルがカードで並び、stub-primary の星が点いている](../images/screen-llm-profiles.png)

![New model profile のシート。Name、Format、Model、Base URL、Proxy、API Key などの欄が縦に並ぶ](../images/screen-llm-new.png)

最低限、入れるのは次の四つである。

- Name: 一覧に出る名前。ほかと区別できればよい。
- Format: `Anthropic`、`OpenAI (Chat Completions)`、`OpenAI (Responses API)` から選ぶ。
- Model: モデルの名前。欄の右の更新のボタンを押すと、API からモデルの一覧を取って選べる。
- API Key: 接続のキー。

OpenAI 互換のサービスや手元のモデルにつなぐときは、「Base URL (optional)」も入れる。ほかの欄は [「LLM プロファイル: モデルごとの接続」](../llm/profiles.md)で説明する。

入れたら、「Test connection」を押す。短いやり取りを一往復して、つながれば `Connected · 3ms · stub-model` のように、かかった時間とモデルの名前が出る。つながらなければ、`Connection failed:` に続けて、相手の応答が出る。残高が足りないときに 402 を返す相手なら、`openai: status 402` で始まる応答がそのまま出るので、原因を読み取れる。

確かめたら「Create」を押す。作ったプロファイルは自動では使われない。カードの「Set active」を押すと、そのプロファイルが有効になり、カードに星が点く。有効なプロファイルを保存し直すと、エージェントには再起動なしですぐに反映される。有効なプロファイルは削除できない。

## 気をつけること

API キーは PostgreSQL の `llm_profiles` に、そのままの文字列で保存される。画面と API は末尾の数文字（`…-key` のようなヒント）しか返さない。データベースのバックアップにもキーが入るので、保管と受け渡しは、キーと同じ扱いにする。

エージェントが読んだツールの出力も、LLM の API に送られる。標的の応答や、見つかった資産の情報が、モデルの提供元に渡る。外へ出してはならない情報を扱う環境では、手元で動かすモデルを使う。つなぎ方は[「OpenAI 互換のローカルモデルにつなぐ」](../recipes/local-llm.md)にある。
