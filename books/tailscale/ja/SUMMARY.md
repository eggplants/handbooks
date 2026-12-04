# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [Tailscale とはなにか](intro/what-is-tailscale.md)
  - [動作環境](intro/requirements.md)
  - [Tailscale の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`tailscale up`: tailnet に参加する](basics/up.md)
  - [`tailscale status` / `tailscale ip`: 仲間と IP アドレスを調べる](basics/status.md)
  - [`tailscale ping`: 通信の経路を確かめる](basics/ping.md)

## 第 2 部 クライアントの使い方

- [`tailscaled` と `tailscale` の関係](client/README.md)
  - [ログインの方法](client/login.md)
  - [`tailscale up` / `tailscale set`: 設定を変える](client/up-set.md)
  - [MagicDNS: 名前で呼ぶ](client/dns.md)
  - [`tailscale file`: ファイルを送る](client/file.md)
  - [`tailscale serve`: ポートを tailnet に公開する](client/serve.md)
  - [`tailscale nc` / `tailscale whois`: 接続と相手を調べる](client/nc-whois.md)
  - [サブネットルーター: LAN をつなぐ](client/subnet.md)
  - [exit node: 通信をまとめて中継する](client/exit-node.md)
  - [`tailscale ssh`: 鍵なしで SSH する](client/ssh.md)
  - [`--tun=userspace-networking`: root なしで動かす](client/userspace.md)
  - [困ったときの調べ方](client/diagnose.md)
  - [`headscale` では動かない機能](client/saas-only.md)

## 第 3 部 アクセス制御

- [ポリシーが tailnet を決める](acl/README.md)
  - [grants: 通信を許可する](acl/grants.md)
  - [タグ: サーバーに役割をつける](acl/tags.md)
  - [`ssh` ルール: 誰がどのユーザーで入れるか](acl/ssh-rules.md)
  - [`autoApprovers`: ルートを自動で承認する](acl/auto-approvers.md)

## 第 4 部 headscale

- [`headscale` とはなにか](headscale/README.md)
  - [`headscale` の導入](headscale/install.md)
  - [`config.yaml`: 設定ファイル](headscale/config.md)
  - [`headscale users` / `headscale nodes`: ユーザーとノードを管理する](headscale/users-nodes.md)
  - [ノードの登録: Web 認証と auth key](headscale/register.md)
  - [ルートの承認](headscale/routes.md)
  - [DNS の設定](headscale/dns.md)
  - [DERP: 中継サーバー](headscale/derp.md)
  - [OIDC でログインする](headscale/oidc.md)
  - [運用: バックアップ、API、アップグレード](headscale/operations.md)

## 第 5 部 レシピ

- [自宅のサーバーに外から SSH で入る](recipes/ssh-home.md)
- [Web サービスを特定の人にだけ見せる](recipes/web-limited.md)
- [コンテナを tailnet に参加させる](recipes/container.md)
- [`tailscale status --json` を `jq` で読む](recipes/jq.md)

## 付録

- [`tailscale` コマンド一覧](appendix/cli.md)
- [`tailscaled` のフラグと環境変数](appendix/tailscaled.md)
