# チャンク分析結果の保存（補助機能）

## 目的
この手順は、ChatGPTが作成したチャンク分析結果をJSON形式で検証・保存し、長文教材の分析履歴と進捗を管理するための補助機能です。**JSONをBlenderへ渡して動画を生成するものではありません。**

メインの制作工程は、ChatGPTとの対話で教材分析・全体台本・クリップ別台本・シーン計画を確定し、ChatGPTが生成したBlender Pythonコードを利用者が確認してBlenderで実行する方式です。

## 1. 分析結果を保存する場合
1. `input/processed/chunks/chunk_001.md` を開きます。
2. `input/processed/manifest.json` の `source_sha256` を確認します。
3. `ai_prompts/02_chunk_analysis_json.md` の指示に従って、ChatGPTに1チャンク分の分析結果をJSONで作成させます。
4. 返されたJSONを `input/analysis_inbox/chunk_001.json` としてUTF-8で保存します。フォルダがなければ作成してください。

このJSON保存工程は必要な場合だけ使用します。分析内容をChatGPTとの対話で管理する運用では省略できます。

## 2. 保存スクリプトを実行
リポジトリのルートで実行します。

```powershell
python .\\scripts\\save_chunk_analysis.py .\\input\\analysis_inbox\\chunk_001.json
```

成功すると、次のような補助データが作られます。

```text
input/processed/
  manifest.json
  chunks/
    chunk_001.md
  analysis/
    chunk_cards/
      chunk_001.json
```

マニフェストの該当チャンクは `analysis_saved` になります。これは分析結果を保存した状態で、内容の人手確認はまだ完了していないことを表します。

## 3. 内容確認後に完了扱いにする
JSONの内容・引用・段落IDを確認した後、次のように実行します。

```powershell
python .\\scripts\\save_chunk_analysis.py .\\input\\analysis_inbox\\chunk_001.json --mark-reviewed --force
```

確認済みのチャンクだけ `analyzed` になります。 `--force` は既存の分析JSONを置き換えるため、通常は最初の保存時には付けないでください。

## 4. 検証される内容
- manifest.jsonに対象chunk_idが1件だけ存在すること
- 分析JSONのsource_sha256が現在の教材のハッシュと一致すること
- 各分析項目に必要な文字列・配列があること
- 各項目のparagraph_idsが対象チャンクに含まれていること
- key_factsのkindがfactまたはinterpretationであること

不一致がある場合は保存を中止し、エラーを表示します。別教材の分析結果を誤って混ぜないためのチェックです。

## 5. 注意
- source_sha256 はチャンク本文のハッシュではなく、取り込み時の教材全文のハッシュです。必ずmanifest.jsonからコピーします。
- 取り込み元の文章を変更して再分割した場合、古い分析JSONは新しいマニフェストに登録できません。新しい原文に対して再分析してください。
- `--force` で既存ファイルを上書きする前に、必要な分析結果をバックアップしてください。
- 教材本文や分析結果に個人情報・機密情報が含まれる場合、GitHubへコミットしないでください。
