# ChatGPT用プロンプト：チャンク分析JSONの作成

## 目的
指定された1チャンクだけを分析し、後続の全体統合処理で機械的に読み込めるJSONを出力します。複数チャンクを一度に分析せず、必ず1チャンクずつ処理します。

## 分析ルール
- 原文に書かれていない事実・数値・因果関係を追加しない。
- 原文にある事実と、説明上の解釈を区別する。
- 重要な主張には必ず段落IDを付ける。
- key_facts の evidence_quote は、対象チャンクの原文からそのまま短く抜き出す。
- 不明なことは推測で埋めず、open_questions に記録する。
- 重要な手順・例外・注意事項・数値を要約で落とさない。
- 出力はJSONオブジェクト1個のみ。Markdownコードフェンスや前置き・後書きを付けない。
- JSONの文字列内で改行・引用符を正しくエスケープする。

## 出力スキーマ
{
  "chunk_id": "chunk_001",
  "source_sha256": "manifest.jsonに記録されたsource_sha256をそのまま記載",
  "summary": "このチャンクの要約",
  "learning_points": [
    {"text": "学習者が理解すべきポイント", "paragraph_ids": ["p0001"]}
  ],
  "key_facts": [
    {
      "kind": "fact",
      "claim": "原文に基づく重要な事実・数値",
      "evidence_quote": "原文からの短い直接引用",
      "paragraph_ids": ["p0001"]
    }
  ],
  "terms": [
    {"term": "用語", "definition": "原文に基づく説明", "paragraph_ids": ["p0001"]}
  ],
  "procedures": [
    {"step": "手順名・番号", "description": "作業内容", "paragraph_ids": ["p0001"]}
  ],
  "cautions": [
    {"text": "注意点・例外・禁止事項", "paragraph_ids": ["p0001"]}
  ],
  "open_questions": [
    {"question": "原文だけでは確定できない点", "reason": "なぜ確認が必要か", "paragraph_ids": ["p0001"]}
  ]
}

## 入力
- chunk_id：対象ファイル名のchunk番号
- source_sha256：manifest.jsonのsource_sha256
- 原文：chunk_XXX.mdの「原文」部分
- 段落ID：chunk_XXX.md冒頭の「段落ID」

空の項目は空配列 [] にしてください。該当する情報がないことを、推測で補ってはいけません。
