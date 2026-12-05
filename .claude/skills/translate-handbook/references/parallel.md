# 複数のハンドブックを並行して訳す

一冊ずつ順に訳すと、本の数だけ時間がかかる。本どうしは独立しているので、1 冊に 1 人の担当者（サブエージェント）を立てて並行して訳せる。一冊の中は、用語と文体をそろえるために、必ず一人で訳す。

量の目安（2026-12-05 に、ja が 32〜56 ページの 11 冊を並行して訳したとき）: 担当者 1 人あたり 28〜48 分、49 万〜76 万トークン。製品の画面のスクリーンショットを英語の UI で撮り直した mikopbx だけが、112 分、90 万トークンだった。11 人の合計は約 700 万トークンで、全体は 2 時間ほどで終わった。実行する前に、ユーザーにこの規模を伝える。

## 1. 準備

作業は、本ごとの git worktree で行う（担当者が互いのファイルに触れないようにするため）。スキルがまだコミットされていないときは、スクリプトはメインの作業ツリーの絶対パスで呼ぶことになる。

```console
$ cd "$REPO"
$ for id in ghq sed gawk; do   # zsh では、変数を空白で分割しない。列挙を直接書く
>   git worktree add -b translate-$id-en ../handbooks-$id-en master
>   (cd ../handbooks-$id-en && pnpm install --frozen-lockfile && mkdir -p refs \
>     && ln -sfn "$REPO/refs/sloptrim" refs/sloptrim)
> done
```

- `refs/sloptrim` は、メインの作業ツリーに `scripts/install_sloptrim.sh` で一度だけ置き、各 worktree からリンクする。読み取り専用で使う。
- `pnpm install` はストアのハードリンクを使うので、数秒で終わる。`mise run init` は不要（`node scripts/build.mjs <id>` と `rumdl` を直接呼ぶ）。

## 2. 担当者を立てる

1 冊に 1 人。プロンプトは短くし、共通の部分は references/agent-brief.md に任せる。ブリーフをスクラッチパッドに置き、パスを渡す。

```text
担当: `<id>` の英語版（`<id>` = `<id>`）。
最初に、次のブリーフを Read で全文読み、書いてあるとおりに進めてください。
<スクラッチパッド>/AGENT_BRIEF.md

この本の特記事項:
- ja は N ページ、SVG の図 M 枚、約 X 万字。`books/<id>/en/` はまだ無い。
- （PNG と JPG の有無、日本語を含む console の行の性質、製品に固有の事情）
```

特記事項には、本ごとの事情を書く。

- コードブロックの中の日本語（references/translating.md の分類 1〜3）が多い本は、どれが分類 1（そのまま）かの見当を書く（`length("あいう")` のような、日本語の文字の扱いを見せる例）。
- PNG、JPG の画像がある本は、中身を見て決めることと、製品の画面のスクリーンショットを撮り直すかどうかの方針を書く。
- すでに英語版が一部ある本は、続きから訳し、既存の注記を消すことを書く。

担当者に、コミット、push、プルリクエストはさせない。サブエージェントの規則で、報告のファイルは書けないので、報告は最後のメッセージとして返させる。

## 3. 担当者の報告を確かめる

担当者の報告をそのまま信用しない。終わるたびに、自分でも検査する。

```console
$ cd ../handbooks-<id>-en
$ python3 -I "$SKILL/scripts/verify_translation.py" books/<id>
```

これは、変更の範囲、ビルド、`check_translation.py --built`、rumdl、`check_book.py --lang en`、slop、残った注記、英語と日本語の長さの比を一度に調べる。長さの比が中央値の 0.65 倍を下回るページは、訳し漏らしの疑いがある。ほかに、ja と英語を並べて数ページを読む。

## 4. 全冊を結合して確かめる

本ごとのブランチは、互いに独立している。公開の前に、すべてを一つの作業ツリーに集めて、CI（`mise run ci`）と同じことをする。

```console
$ git worktree add -b integration-tmp ../handbooks-integration master
$ cd ../handbooks-integration
$ for id in ghq sed; do rm -rf books/$id/en; cp -r ../handbooks-$id-en/books/$id/en books/$id/en; \
>   cp ../handbooks-$id-en/books/$id/LANGS.md books/$id/LANGS.md; done
$ pnpm install --frozen-lockfile && rumdl check . && node scripts/build.mjs
```

見るのは、lint が通ること、全冊のビルドが通ること、トップページのカードに日本語と English の説明が並ぶこと、各本の `ja/` と `en/` の `search_plus_index.json` が別の言語であること。確かめたあと、worktree とブランチを消す。

## 5. 共有の部分で見つかった問題

英語版を足すと、共有の部分の問題が表に出る。今回の実行で見つかったもの（修正は `fix-english-edition-infra` ブランチ）。

- 英語版の検索が壊れる: gitbook-plugin-search-pro が、索引を全言語で一つの変数に持つ。HonKit は言語を並列に作るので、同じ URL のページが上書きし合い、`ja/` と `en/` の `search_plus_index.json` がバイト単位で同一になる。`pnpm patch` で、索引を `this.output.root()` ごとに分けて直す。
- サイドバーの英語の題名が `…` で切れる: テーマの `white-space: nowrap`。`plugins/handbooks` の CSS で `white-space: normal` にする。
- ja の表のセルの `\|` が HonKit で壊れる: `check_translation.py` が `table-pipe`（ソース）と `tables`（`--built`）で見つける。

担当者はこれらを直さず、報告に書く。直すかどうかは、ユーザーが決める。

## 6. 終わったら

- 担当者の訳語表（`$S/glossary.tsv`）を、`glossaries/<id>.tsv` の形式にそろえて置く（`glossaries/README.md`）。ja を直して英語版に反映するときに、同じ訳語を使うためである。
- 担当者の「原本で見つけたこと」を、ja の指摘として一つのファイルにまとめ、ユーザーに渡す。ja を直すかどうかは、ユーザーが決める。直すときは、同じ内容の英語のページも直す。
- コミット、push、プルリクエストは、ユーザーが承認したときだけ行う。ブランチは本ごと（`translate-<id>-en`）に分け、共有の修正は別のプルリクエストにする。共有の修正を先に入れる。
