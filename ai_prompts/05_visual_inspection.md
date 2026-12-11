# 映像品質検査プロンプト

`output/inspection/contact_sheet.png`（各クリップ中間時刻の代表フレーム）と
`script/lesson_outline.md`、`input/job_posting.json` を見て、クリップごとに
次の観点で検査してください。

## 観点

1. 字幕が画面からはみ出していないか、読める大きさか
2. ラベル同士が重なって読めなくなっていないか
3. 人物・商品・袋・台車の位置関係が作業手順と一致しているか
4. 作業手順と映像内容が一致しているか（原文にない作業が映っていないか）
5. 色が青白く色あせていないか、暗すぎ・明るすぎでないか
6. 主要な対象が画面の端で切れていないか

## 出力

結果を `output/inspection/inspection.json` に記録してください。

```json
{
  "video": "output/final/final.mp4",
  "clips": [
    {
      "clip_id": "clip_001",
      "result": "pass",
      "issues": [],
      "checked_by": "ai",
      "note": ""
    }
  ]
}
```

- `result` は `pass` か `fail`。fail の場合は `issues` に具体的な問題を書く。
- fail のクリップだけを再生成する（`scripts/render_clip.py <clip_id>`）。
  全クリップを作り直さない。
- 人が確認した場合は `checked_by` を `human` にする。
- 検査は代表フレームによる確認であり、全フレームの保証ではない。
  完成動画の全編再生確認は人が行う。
