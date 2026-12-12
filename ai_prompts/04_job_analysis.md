# 求人文章の構造化プロンプト

求人文章を、作業マニュアル動画制作のための中間JSONに変換してください。

## 入力

`input/source.txt` の求人文章全文。

## 出力

`input/job_posting.json` として、次の形のJSONだけを出力してください。

```json
{
  "title": {"value": "仕事の名前", "source": "原文の該当箇所", "kind": "fact"},
  "workplace": {"value": "勤務地", "source": "原文の該当箇所", "kind": "fact"},
  "environment": [{"value": "作業環境", "source": "原文の該当箇所", "kind": "fact"}],
  "steps": [
    {
      "order": 1,
      "action": "作業手順",
      "quantity": {"value": "数量", "source": "原文の該当箇所", "kind": "fact"},
      "tools": {"value": "道具", "source": "原文の該当箇所", "kind": "fact"},
      "condition": null,
      "source": "原文の該当箇所",
      "kind": "fact"
    }
  ],
  "items_to_bring": [{"value": "持ち物", "source": "原文の該当箇所", "kind": "fact"}],
  "clothing": [{"value": "服装", "source": "原文の該当箇所", "kind": "fact"}],
  "prohibitions": [{"value": "禁止事項", "source": "原文の該当箇所", "kind": "fact"}],
  "cautions": [{"value": "安全上の注意・条件", "source": "原文の該当箇所", "kind": "fact"}],
  "unknowns": ["原文から分からない点"]
}
```

## ルール

- 原文に書かれていない作業（検品、バーコード読み取りなど）を追加しない。
- `kind: "fact"` の項目には、必ず原文の該当箇所を `source` に引用する。
- 推測で補った項目は `kind: "inference"` とし、`source` は空でよい。
- 手順の順序・数量・条件は原文どおりに保持する。
- 給与・解約ルールなど、作業手順と関係ない情報は手順に入れない。
- 分からない点は推測で埋めず、`unknowns` に列挙する。
- 出力後は `python scripts/job_schema.py input/job_posting.json` で検証する。
  不合格の場合は指摘を直して再出力する。
- 検証に合格したら、人が内容を確認・修正してから台本・シーン設計へ進む。
