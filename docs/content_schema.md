# 教材データ仕様（共通スキーマ案）

## 1. 基本方針

教材本文をBlenderスクリプトから分離し、テーマごとに独立したデータファイルとして保存する。初期版ではJSON形式を採用する。JSON自体を教材テーマに限定せず、あらゆる分野で共通利用する入力形式とする。

## 2. ファイル配置案

```text
content/
  json-basics/
    lesson.json
    assets/
  warehouse-safety/
    lesson.json
    assets/
  science-water-cycle/
    lesson.json
    assets/
```

## 3. 共通データ例

```json
{
  "schema_version": "1.0",
  "lesson_id": "json-basics",
  "title": "JSONの基本",
  "category": "it",
  "language": "ja-JP",
  "audience": "初学者",
  "difficulty": "beginner",
  "estimated_duration_sec": 300,
  "learning_goals": [
    "JSONの役割を説明できる",
    "基本的なデータ型を見分けられる"
  ],
  "template": "lecture",
  "visual_theme": "clean_lowpoly",
  "scenes": [
    {
      "scene_id": "intro",
      "type": "title",
      "duration_sec": 6,
      "title": "JSONってなに？",
      "narration": "JSONはデータをやり取りするための形式です。",
      "visual": {
        "component": "data_transfer",
        "emphasis": ["JSON"]
      }
    },
    {
      "scene_id": "example",
      "type": "code_explanation",
      "duration_sec": 18,
      "title": "データを整理して表す",
      "body": "名前や年齢などを項目ごとにまとめます。",
      "code": "{\n  \"name\": \"Tanaka\",\n  \"age\": 26\n}",
      "narration": "項目名と値を組み合わせて情報を表します。",
      "visual": {
        "component": "code_card",
        "emphasis": ["name", "age"]
      }
    }
  ],
  "sources": [
    {
      "title": "参照資料名",
      "url": "https://example.com/",
      "accessed_at": "2026-12-11"
    }
  ],
  "metadata": {
    "author": "",
    "created_at": "",
    "notes": ""
  }
}
```

## 4. 主要フィールド

| フィールド | 必須 | 説明 |
|---|---:|---|
| schema_version | 必須 | データ仕様のバージョン |
| lesson_id | 必須 | 教材を一意に識別するID |
| title | 必須 | 教材タイトル |
| category | 必須 | ジャンル分類 |
| language | 必須 | 主言語（例 ja-JP） |
| audience | 推奨 | 対象者 |
| difficulty | 推奨 | beginner / intermediate / advanced |
| estimated_duration_sec | 推奨 | 想定動画尺 |
| learning_goals | 推奨 | 学習後にできるようになること |
| template | 必須 | 動画テンプレート |
| scenes | 必須 | シーンの配列 |
| sources | 推奨 | 参考資料・出典 |
| metadata | 任意 | 制作情報 |

## 5. シーン設計

共通フィールド：
- scene_id：シーンID
- type：シーン種別
- duration_sec：表示時間
- title：見出し
- body：説明文
- narration：ナレーション原稿
- visual：表示コンポーネントと設定

初期対応するscene type：
- title：タイトル
- explanation：文章解説
- code_explanation：コード解説
- concept：概念図
- steps：手順説明
- comparison：比較
- list：箇条書き
- quiz：確認問題
- summary：まとめ

ジャンル固有のデータはvisualの設定に追加し、共通フィールドを壊さない。

## 6. バリデーション方針

- schema_version、lesson_id、title、category、language、template、scenesを確認
- scene_idの重複を禁止
- duration_secは0より大きい数値
- scene typeが対応一覧に存在するか確認
- visual.componentが登録済みコンポーネントか確認
- コード・字幕・ナレーションの文字数上限を確認
- 参照URL・ライセンス情報は取得・確認できた範囲で記録
- 未対応フィールドは警告し、無言で無視しない

## 7. 将来の互換性

スキーマ変更時はschema_versionを更新し、古い教材データを変換する移行処理を用意する。教材データを一括で書き換えるのではなく、読み込み時の互換レイヤーを設ける。
