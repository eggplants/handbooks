---
name: translate-handbook
description: add-handbook で書いた日本語のハンドブック（books/<id>/ja/）を、英語版（books/<id>/en/）に翻訳する。文章、見出し、目次、図の中の文字、alt を訳し、構造と実行例を原本のまま保ち、sloptrim の観点で英語の AI くささを取り除く。URL は /<id>/en/ になり、言語の選択と切り替えに英語が加わる。「〇〇 のハンドブックを英語にして」「〇〇 の英語版を作って」「ja を en に翻訳して」「英語版の続きを訳して」のような依頼で使う。add-handbook で日本語版を書き終えたあとの続きの工程である。books/<id>/en/ が一部だけ訳されているときの続きにも使う。
---

# ハンドブックを英語に訳す

日本語のハンドブックを、英語の技術文書として自然に読める英語版にする。事実、構造、実行例は日本語版（原本）のまま、文は英語で言い直す。訳し終えたら、sloptrim の観点（<https://github.com/seyedehsanhadi/sloptrim>）で、翻訳調と AI くささを取り除く。

以下、このスキルのディレクトリを `$SKILL`、add-handbook のスキルのディレクトリを `$AH`（`$SKILL/../add-handbook`）、リポジトリのルートを `$REPO`、ハンドブックの id を `<id>`、`$REPO/books/<id>` を `$BOOK`、スクラッチパッドの絶対パスを `$S` と書く。

## 前提と入力

- `$BOOK/ja/` が書き終わっていて、`mise run ci` が通っている。日本語版がまだ公開されていなくてもよい。ただし、原本が変わると英語版も直すことになるので、日本語版の見直しが終わってから訳す。
- 依頼から `<id>` を読み取る。読み取れなければ聞く。
- `$BOOK/en/` が既にあるときは、新しく作らずに、どこまで訳されているかを見る。`check_translation.py "$BOOK" --partial` で、訳した、まだの、食い違うページが分かる。続きから訳す。
- 範囲の指定がなければ、本全体を訳す。ページ数が多くても、一部のページだけを訳して終わりにしない。

作業は、add-handbook と同じく、メインの作業ツリーではなく git worktree の中で行う。日本語版の PR がまだマージされていなければ、そのブランチから切る。

```console
$ git worktree add -b translate-<id>-en ../handbooks-<id>-en master
$ cd ../handbooks-<id>-en && mise run init
```

worktree では `node_modules/` と `refs/` が空である。スクリプトは worktree の `.claude/skills/` のものを使う。

## 進め方

1. 規範を読み込む（references/humanizing.md、references/translating.md）
2. 英語版の雛形を作る
3. 目次と訳語表を先に作る
4. 本文をページごとに訳す
5. 図を訳す
6. 英語を整える
7. 点検する
8. 報告する
9. 公開する。ユーザーが承認したときだけ

### 1. 規範を読み込む

次の三つを読む。

- `references/translating.md`: 何を訳し、何を訳さず、構造をどう保つか。見出し、文、リンク、図の規則。
- `references/humanizing.md`: sloptrim の観点を、翻訳に合わせて読み替えたもの。
- `$REPO/refs/sloptrim/` の `SKILL.md` と `references/patterns.md`: sloptrim の原典。`scripts/install_sloptrim.sh` で、固定したバージョンを置く。

```console
$ "$SKILL/scripts/install_sloptrim.sh"
```

sloptrim をスキルとして読み込む（Skill ツールで呼ぶ）ことはしない。そのスキルは「出力を黙る」「ファイルをその場で書き換える」を前提にしていて、翻訳の工程と合わない。原典は、観点の出どころとして読む。

### 2. 英語版の雛形を作る

```console
$ python3 "$SKILL/scripts/add_lang.py" <id> --repo "$REPO" \
    --description "Using acme, which runs the tasks written in acme.toml"
```

`--description` は英語の一文で、「Using <名前>, which …」の形にする。トップページと言語の選択ページに、英語の説明として出る。スクリプトは `$BOOK/en/` に `book.json`、`SUMMARY.md` と `README.md` の仮のページ、`styles/website.css` を作り、`ja/images/` の図をコピーし、`LANGS.md` に `- [English](en/)` を足す。既にあるファイルは残す。

### 3. 目次と訳語表を先に作る

`$BOOK/ja/SUMMARY.md` の項目名（＝各ページの H1）を、部の見出しも含めてすべて英語にし、`$S/glossary.tsv`（日本語、英語）にまとめる。見出しは本全体の用語を決めるので、本文より先に訳す。そのうえで、ja の本文を一通り読み、頻出する用語（動作、状態、役割を表す語）を足す。以後の訳は、この表に従う。

すでに訳した本には、`$SKILL/glossaries/<id>.tsv` に訳語表がある（形式は `glossaries/README.md`）。あれば、先にそれを `$S/glossary.tsv` にコピーして読み、続きの訳はそれに従い、新しい語を足す。訳し終えたら、`$S/glossary.tsv` を同じ形式にそろえて、`$SKILL/glossaries/<id>.tsv` に置く。

`en/SUMMARY.md` には、まだ全項目を書かない。ページを訳すたびに、そのページの項目を、ja と同じ順序の位置に足す。ファイルのない項目を先に並べると、作業の途中のビルドが壊れたり、空のページが公開されたりするおそれがある。

### 4. 本文をページごとに訳す

`SUMMARY.md` の順に、一ページずつ訳す。`$BOOK/en/` に ja と同じパスのファイルを作る。規則は references/translating.md にある。毎回守るのは次の三つである。

- 構造を ja と同じにする: 見出しの数と階層、段落、リストの項目、表の行、コードブロック。
- `console` ブロックの、日本語を含まない行（コマンドと実際の出力）は、ja から一字も変えずに写す。日本語を含む行の扱いは、references/translating.md の「コードブロックの中の日本語」にある。インラインコードも変えない。
- 事実、数、保留、帰属を足さず、落とさない。

ページを訳すたびに、`check_translation.py "$BOOK" --partial` で、そのページの ERROR をなくす。

### 5. 図を訳す

`en/images/` にコピーされている図の文字を、`svg_strings.py` で取り出して訳し、書き戻す。

```console
$ python3 "$SKILL/scripts/svg_strings.py" extract "$BOOK/en/images/<図>.svg" > "$S/strings.json"
$ # strings.json の text を英語にする
$ python3 "$SKILL/scripts/svg_strings.py" apply "$BOOK/en/images/<図>.svg" "$S/strings.json" "$BOOK/en/images/<図>.svg"
$ "$AH/scripts/render_svg.sh" "$S/png" "$BOOK"/en/images/*.svg
```

PNG を Read ツールで一枚ずつ見る。英語は日本語より横に長くなりやすく、文字がはみ出したり重なったりする。手順は references/translating.md の「図」にある。

### 6. 英語を整える

訳し終えたページから、references/humanizing.md の観点で英語を読み直し、直す。本全体を訳してから一度に直すと、同じ直しを何十回も繰り返すことになるので、数ページ訳すごとに直し、訳語表と文の癖を早めにそろえる。

- 保守モード、Plain / clear の文体にする。意見や冗談や脱線を足さない。

- 構造（段落、リスト、表、見出し）は変えない。

- 検出器（`detect.py`）は、第三者のコードを実行するので、ユーザーが許可したときだけ使う。許可がなければ、観点を目で読むだけで進める。許可があれば、`slop_report.py` で一冊ぶんのスコアを一覧し、スコアの高いページから直す。

  ```console
  $ python3 "$SKILL/scripts/slop_report.py" "$BOOK" --min-score 21 --detail
  ```

### 7. 点検する

次の順に進める。見つけたものは直してから、次へ移る。

1. 構造の検査。ERROR をすべて直し、WARN を一つずつ見て判断する。全ページを訳し終えたら、`--partial` を外す。

   ```console
   $ python3 "$SKILL/scripts/check_translation.py" "$BOOK"
   ```

2. 原本との照合。ページごとに、数、固有名、保留、帰属、順序が ja と合っているかを、ja と英語を並べて読む。`check_translation.py` は構造しか調べないので、意味のずれは人の目で見つける。

3. 通読と共通の点検。`check_book.py "$BOOK" --lang en` は、日本語の表記規則も調べる。`summary`（H1 との一致、`&lt;` の書き方）、`link`、`template`（`{{ }}` の扱い）、`privacy`、`svg`、`publish`、`built`（ビルド後の `{{ }}` の消失、言語の選択ページのリンク）は英語版でも意味がある。`version-note` と `crossref` は日本語の書き方だけを対象にするので、出ても無視する。`heading` は、「`cmd`: 説明」の形と「 / 」の区切りが英語の見出しにも当てはまるので、一つずつ判断する。`privacy` と `publish` には何も出ないようにする。そのうえで、つないだ本（`SUMMARY.md` の順に `en/` の各ページ）を通読し、訳語の揺れ、数の食い違い、見出しの形、翻訳調が残っていないかを見る。

4. `mise run ci`（lint と全ハンドブックのビルド）を通す。`en/` のページは rumdl の対象でもある。

5. ビルドのあとに、表のセルの数を確かめる。`\|` を含む表のセルは、HonKit で割れる。

   ```console
   $ python3 "$SKILL/scripts/check_translation.py" "$BOOK" --built
   ```

6. 画面で確かめる。ツールバーの言語の切り替えで日本語と英語を行き来できること、言語の選択ページに English が出ること、図が表示されること、サイドバーの項目が英語であることを見る。

   ```console
   $ "$AH/scripts/shoot_pages.sh" "$REPO" "$S/png" <id>/index.html <id>/en/index.html \
       <id>/en/<図のあるページ>.html
   ```

7. 検索を試す。英語版の検索（search-pro）が英語の語で当たることを確かめる。

### 8. 報告する

日本語で、次の見出しに分けて報告する。

- 内容: 訳したページ数と図の数、訳語表の主な決め（用語、見出しの形）
- 原本から変えたところ: 英語版で落としたもの（日本語の表記だけにかかわる記述）、差し替えたもの（日本語の資料へのリンク）、段落を合わせたり割ったりしたところと、その理由
- 原本で見つけたこと: ja の誤りや、実行例と本文の食い違い。直すかを尋ねる
- 英語の整え方: sloptrim の観点をどう使ったか。検出器を実行したか、しなかったか（許可の有無）
- 確認してほしいこと: 訳に自信のない箇所、訳せなかった日本語の例
- 次の操作: `mise run serve <id>` で <http://localhost:4000/en/> から読めること、公開してよいか

### 9. 公開する

push は外に出る操作なので、ユーザーが承認したときだけ行う。手順は add-handbook の `references/publishing.md` に従い、次のように読み替える。

- 公開される URL は `<サイトの URL>/<id>/en/`。
- コミットするのは `books/<id>/en/` と `books/<id>/LANGS.md`。`refs/` は入れない。
- ブランチは `translate-<id>-en`。プルリクエストのタイトルは「<名前> のハンドブックを英語に訳す」。
- 英語版が、日本語版と同じ事実を載せているかが、プルリクエストでの確認の中心になる。原本から変えたところを本文に書く。

## 複数の本を並行して訳すとき

本どうしは独立しているので、1 冊に 1 人の担当者を立てて並行して訳せる（一冊の中は一人で訳す）。担当者へのブリーフの雛形は references/agent-brief.md、準備から結合しての確認までは references/parallel.md にある。担当者の報告は信用せず、終わるたびに `scripts/verify_translation.py` で自分でも検査する。

## 日本語版を直したとき

ja のページを直したら、同じ内容の英語のページも直す。訳語は `$SKILL/glossaries/<id>.tsv` に従い、新しい語を足す。どのページが直ったかは、`git diff <基準> -- books/<id>/ja` で分かる。直したページに `check_translation.py` をかけると、構造の食い違いがすぐに見える。ja の見出しや構成を変えたときは、`en/SUMMARY.md`、リンク、図も合わせる。
