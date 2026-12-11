# クリップ単位レンダリングと再生成

## レンダリング

```powershell
# プレビュー（低解像度）
python .\scripts\render_clip.py clip_001 --preview
# 本番
python .\scripts\render_clip.py clip_001
# 部分確認
python .\scripts\render_clip.py clip_001 --preview --frame-end 90
```

結果は `output/clips/clip_001/render_log.json` と `render.log` に残り、
マニフェストの状態が `rendered` / `failed` に更新されます。

## 失敗したとき

失敗すると、自動で次が行われます。

1. エラーの種類・メッセージ・該当行をログから抽出
2. よくあるエラー（バージョン差、edu_libに無い関数、素材不足など）の
   対処ヒントを表示
3. `output/clips/clip_001/regenerate_prompt.md` に、
   ChatGPTへ渡して該当クリップだけ直してもらうための材料を作成

既存ログの解析だけ行う場合:

```powershell
python .\scripts\render_clip.py clip_001 --analyze-only
```

再生成プロンプトには、エラー内容、対処ヒント、守ること
（字幕を変えない、edu_libを使う等）、現在のスクリプト全文が入ります。
修正版を受け取ったら `generated/clips/clip_001.py` を置き換え、
品質チェックとプレビューレンダリングで確認してください。
