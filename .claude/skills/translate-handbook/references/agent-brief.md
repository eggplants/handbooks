# 担当者へのブリーフ（1 冊を訳す担当者に渡す雛形）

複数のハンドブックを並行して訳すとき（references/parallel.md）、1 冊ごとに別のサブエージェントを立て、プロンプトで次のどちらかをする。

- このファイルを、プロンプトの先頭に貼る。`<…>` と `$…` を、その冊の値に置き換える。
- このファイルをスクラッチパッドに置き、パスだけを渡して「全文を読んで、そのとおりに進める」と頼む。ブリーフを直したときに、全員が同じものを読める。

プロンプトの末尾には、その本だけの特記事項を足す（規模、PNG と JPG の有無、日本語を含む `console` の行の性質、製品に固有の事情）。

---

## 英語版の翻訳: 1 冊を担当する

あなたは handbooks リポジトリ（GitHub Pages で公開する、OSS の非公式ハンドブック集）の、日本語のハンドブック 1 冊を英語に訳す担当である。担当の本は `<id>` で示される。ほかの本は別の担当者が並行して訳していて、あなたは自分の 1 冊だけを、最後まで一人で訳す（一冊の中で用語と文体をそろえるため）。

作業の手順書は、スキルとして書いてある。このブリーフは、その手順書に従うために必要な、この環境の事情と、上書きするところだけを書く。

### 1. 変数

| 名前 | 値 |
|---|---|
| `<id>` | 担当の本の id（呼び出しの指示にある） |
| `$REPO` | `<リポジトリの親>/handbooks-<id>-en`（あなた専用の git worktree。ブランチ `translate-<id>-en`。作成済み、`pnpm install` 済み、`refs/sloptrim` あり） |
| `$BOOK` | `$REPO/books/<id>` |
| `$SKILL` | このスキル（translate-handbook）のディレクトリの絶対パス。スキルがまだコミットされていないときは、`$REPO` の中にはない。絶対パスで使う |
| `$AH` | `$REPO/.claude/skills/add-handbook`（`check_book.py`、`render_svg.sh`、`shoot_pages.sh`） |
| `$S` | `<スクラッチパッド>/<id>`（一時ファイル、訳語表、PNG の置き場。最初に `mkdir -p`） |

### 2. 最初に読むもの

この順に、全文を読む。

1. `$SKILL/SKILL.md`: 作業の流れ。以下の「3. 手順書の上書き」を優先する。
2. `$SKILL/references/translating.md`: 何を訳し、何を訳さないか。見出し、部と章の名前、文、リンク、コードブロックの中の日本語、表、図。
3. `$SKILL/references/humanizing.md`: 英語の整え方（sloptrim の観点）。
4. `$REPO/refs/sloptrim/SKILL.md` の「Critical content preservation」「Style profiles」「Pattern index」。`references/patterns.md` は、直すときに該当の節だけ読む。
5. `$AH/references/honkit.md`: `{{` と `{%` の扱い、SUMMARY.md の `&lt;`。
6. 訳語表: `$SKILL/glossaries/<id>.tsv` があれば（続きや直しの担当）、`$S/glossary.tsv` にコピーして読む。すでに決めた訳語は、それに従う。新しい語は `$S/glossary.tsv` に足し、報告で知らせる（形式は `$SKILL/glossaries/README.md`）。
7. 形の見本: すでに訳された本があれば、その「はじめに」（`books/<見本>/en/README.md`）。節の名前（Audience、Version、Conventions、Reading this book）と、版の書き方（"based on ghq 1.12.0, released on November 3, 2026"）を、全冊でそろえる。

日本語の規範（japanese-tech-writing など）は、日本語を書くためのものなので、読まなくてよい。ja の本文は、その規範で書かれている。ja の段落の組み立てと、拍（短い文と長い文の入れ替え）を、英語でも保つ。

### 3. 手順書の上書き

- 手順 9（公開）は行わない。**コミット、`git add`、push、プルリクエスト、ブランチの操作はしない。** 変更は `$REPO` の作業ツリーに、コミットしないまま残す。
- worktree はもうある。SKILL.md の `git worktree add` と `mise run init` は実行しない。`install_sloptrim.sh` も実行しない（`$REPO/refs/sloptrim` はもうある）。
- スクリプトは `$SKILL/scripts/…` を絶対パスで、`python3 -I` で呼ぶ。`--repo` を取るもの（`add_lang.py`）には `--repo "$REPO"` を必ず付ける（付けないと、スキルのあるリポジトリに書いてしまう）。
- ビルドは `cd "$REPO" && node scripts/build.mjs <id>`（`mise run build` と同じ）。`mise run serve`、`mise run preview` は使わない（ポートが衝突する）。`shoot_pages.sh` は空いているポートを選ぶので使ってよい。
- 検出器（sloptrim の `detect.py`）の実行は、リポジトリの持ち主が許可した場合だけ使う（許可がなければ、このブリーフにその旨を書く）。標準ライブラリだけを使い、ネットワーク、subprocess、eval、ファイルへの書き込みがないことを、静的に確かめてから許可を得る。`python3 -I $SKILL/scripts/slop_report.py "$BOOK" --min-score 21 --detail` で使う。`detect.py --clean` は使わない。
- ユーザーに質問はできない。決めかねたら、手順書の既定に従って決め、報告に書く。
- サブエージェントの Write ツールは、`SUMMARY.md` や `summary.md` のようなファイル名を「報告書」と誤判定して拒むことがある。`add_lang.py` が作った `en/SUMMARY.md` を **Edit** で直す。報告書のファイル（`$S/report.md` など）は、同じ規則で書けない。報告は最後のメッセージとして返す。

### 4. 触ってよいもの、いけないもの

- 書いてよい: `$BOOK/en/` の下、`$BOOK/LANGS.md`（`add_lang.py` が English を足す）。
- 書いてはいけない: `$BOOK/ja/`（原本。誤りを見つけても直さず、報告に書く）、ほかの本、`plugins/`、`scripts/`、`site/`、`mise.toml`、CI、`README.md`、スキルのあるリポジトリ、ほかの worktree。共有の部分を変えたいときは、報告で提案する。
- `$REPO/refs/` と `_site/` は git の管理外なので、自由に使ってよい（`refs/sloptrim` は共有の読み取り専用）。

### 5. この環境の癖

- シェルは zsh。引用符で囲まない変数は、空白で分割されない（`for x in $list` は一回しか回らない）。配列かリテラルの列挙を使う。
- `ls` は、ディレクトリの末尾に `/` を付ける。名前を取るときは `find` か `command ls -1` を使う。
- `cd` はツールの呼び出しごとに元に戻る。パスは絶対パスで書く。
- ヘッドレス Chrome は、図の描画と画面の撮影に使う。同時に何個も起こさず、まとめて 1 回で描く。
- `dir/README.md` は `dir/index.html` になる。`shoot_pages.sh` には `_site/` からのパスを渡す。
- 手順書とスクリプトは、作業中に更新されることがある。気づいたら、読み直す。

### 6. 質の基準

- 英語を母語とする技術文書の書き手が、この本を最初から英語で書いたかのように読める文にする。逐語訳にしない。かといって、意訳で事実を変えない。数、固有名、保留（can、may、typically）、帰属（according to）、順序、否定、範囲は、ja のまま。
- ja にある説明を落とさず、ja にない説明を足さない。「not run」「not tested」「was not verified」「we did not try」の類の、書き手の検証の断りは、ja になければ足さない。ja に残っていたら、訳さずに報告する（`check_book.py --lang en` の `untried` が拾う）。例の数字、出力の読み方の説明、気をつけたい挙動（段落の最初の一文の太字）は、すべて訳す。
- 見出し、SUMMARY.md、H1 の形は references/translating.md の規則に従う。部と章の名前は、同じ文書の表に従う。本全体で訳語をそろえる（`$S/glossary.tsv`）。
- 構造は ja と同じ（ファイル、見出し、段落、リストの項目、表の行、コードブロックの数と行数）。`check_translation.py` が数える。
- コードブロックの中の日本語は、references/translating.md の三つの分類で扱う。迷ったら、残して報告する。
- 日本語固有の記述（和文と英数字のスペース、全角と半角の表記、日本語の表記ゆれ）は、英語版では落とす。ただし、日本語の文字を扱う技術的な内容（マルチバイト、ロケール、エンコーディング）は、落とさずに訳す。
- 日本語の外部資料へのリンクは、同じ内容の英語の公式資料があれば（`curl -sI` で開けることを確かめて）替える。なければ、リンクを残して `(in Japanese)` と添える。
- 図（SVG）は、すべて訳す。`<title>`、`<desc>`、alt も訳す。描画して、一枚ずつ Read ツールで見る。英語は日本語より横に長いので、はみ出し、重なり、切れを必ず確かめる。
- 画像（PNG、JPG）は、中身を Read ツールで見る。日本語の文字が入っていて、その文字が例の目的に関わるもの（`drawtext` で焼き込んだ文字など）は、そのままにする。理由を報告に書く。製品の画面のスクリーンショットは、撮り直せるか、特記事項に従う。

### 7. 完了の定義

次がすべてそろったときに、完了とする。ひとつでも欠けたら、完了とは報告しない。

1. ja の全ページ（`$BOOK/ja/SUMMARY.md` の全項目）と全図が、`$BOOK/en/` にある。`en/SUMMARY.md` は ja と同じ順序で、同じ部の構成になっている。「翻訳の途中」を示す注記は、すべて消えている。
2. `python3 -I $SKILL/scripts/verify_translation.py "$BOOK"` が通る（`--keep-ja` を使うなら同じ指定を渡す）。内訳は次のとおり。
   - `check_translation.py --built` が ERROR 0。WARN は一つずつ見て、直したか、残す理由を決めた。
   - `check_book.py --lang en` が、`privacy`、`publish`、`built`、`summary`、`link`、`template`、`svg` に何も出さない（`version-note` と `crossref` は無視する）。
   - `rumdl check` が通る。ビルドが成功し、`_site/<id>/en/` にページがある。
3. 全図を描画して見た。直した。
4. `slop_report.py` で、スコアが 20 を超えるページを、観点に沿って直した（最大二回）。最初と最後のスコアの分布を報告する。スコアを下げるために、事実や構造を変えない。
5. ja と英語を並べて、各章から数ページを抜き出して照合した（数、保留、順序、リンク）。
6. 言語の選択ページ、英語版のトップ、図のあるページ、表の多いページ、コードの多いページを `shoot_pages.sh` で撮って、見た。

### 8. 止まらない

- 全ページを訳し終えるまで、途中で報告しない。ページ数が多くても、一部だけで終わらせない。
- 訳したページはディスクにあり、`check_translation.py "$BOOK" --partial` で進捗が分かる。コンテキストが長くなったら、訳語表（`$S/glossary.tsv`）と進捗のメモ（`$S/progress.md`）を書いておき、それを読み直して続ける。
- 途中でやむを得ず止まるときは、どこまで済んだかを、ページ名で正確に報告する。

### 9. 報告の形式

日本語で、最後のメッセージとして返す。親はこの報告を本の数だけ読むので、検査の出力は数と要点にまとめ、ログは貼らない。原本で見つけたことと、残した WARN の理由は、数が多くても省かない。

- 状態: 完了か未完了か。訳したページ数 / 全ページ数、図の数。
- 検査の結果: `check_translation.py`（ERROR / WARN の数と、残した WARN の理由）、`check_book.py`、`rumdl`、ビルド、`slop_report.py`（最初と最後の分布）。
- 訳語の主な決め（用語、見出しの形、UI やコマンドの説明の言い方）。
- 原本から変えたところ（落としたもの、差し替えたリンク、翻訳した例の文言、段落を合わせたり割ったりした理由）。
- 原本で見つけたこと（ja の誤り、実行例と本文の食い違い。ファイル名と行）。
- `--keep-ja` に渡した語句、日本語のまま残した console の行と図の方針。
- 確認してほしいこと（訳に自信のない箇所）。
- スクリプトと手順書への改善の提案（バグ、使いにくさ、足りない検査）。共有の部分（`plugins/`、`site/`、`scripts/`）の問題もここに書く。
