# OIDC でログインする

ユーザーが増えると、管理者が、ノードの登録のたびに `headscale auth register` を実行する運用は、続かなくなる。OpenID Connect（OIDC）に対応する認証基盤（Google Workspace、Keycloak など）があれば、ユーザーはその基盤のアカウントでログインして、ノードを自分で登録できる。

headscale は OIDC の Discovery で設定を自動で取得し、PKCE に対応し、ドメインやメールアドレス、グループでユーザーを絞れる。

**この節の内容は動かして確かめていない。** 認証基盤を用意していないので、headscale のドキュメントにもとづいて説明する。

## 基本の設定

headscale の設定の `oidc` の項に、認証基盤の情報を書く。

```yaml
oidc:
  issuer: "https://sso.example.com"
  client_id: "headscale"
  client_secret: "generated-secret"
```

認証基盤の側では、機密のクライアントを作り、リダイレクト URI に、headscale の `https://<headscale のアドレス>/oidc/callback` を登録する。PKCE は、両方で有効にして、方式を `S256` にすることが、ドキュメントで勧められている。

```yaml
oidc:
  pkce:
    enabled: true
```

## ユーザーを絞る

既定では認証基盤での認証に成功すれば、誰でも登録できる。次のフィルターで絞れる。複数を書けば、すべてを満たす必要がある。

| キー | 内容 |
|---|---|
| `allowed_domains` | メールアドレスのドメインが一致するユーザー |
| `allowed_users` | メールアドレスが一覧にあるユーザー |
| `allowed_groups` | `groups` クレームのグループが一致するユーザー。`scope` に `groups` が要る |

`allowed_domains` と `allowed_users` は、確認済みのメールアドレスを要求する。確認済みの印を送らない認証基盤では、`email_verified_required: false` にする。

## ノードの有効期間

OIDC で登録したノードは、`node.expiry` の期間がたつと、再認証が必要になる。`oidc.use_expiry_from_token: true` にすると、期間を、認証基盤が発行するアクセストークンの期限に合わせる。アクセストークンの期限は短いので、認証基盤側で長くしないと、再認証が頻繁になる。ノードをすぐに失効させるには、`headscale nodes expire` を使う。

## ポリシーでユーザーを指す

ポリシーでは OIDC のユーザーを、メールアドレス、ユーザー名、プロバイダの識別子で指せる。ポリシーでユーザーを参照するには、名前に `@` が一つだけ含まれている必要がある。ユーザー名に `@` が含まれないときは、末尾に `@` を付けて書く。

**OIDC のグループはポリシーでは使えない。** `allowed_groups` で登録できる人を絞ることはできるが、`group:` の定義にグループの所属は反映されない。
