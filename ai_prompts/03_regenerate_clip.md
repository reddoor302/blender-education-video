# クリップ再生成プロンプト（テンプレート）

レンダリングが失敗したクリップだけを直すためのプロンプトです。
通常は `scripts/render_clip.py <clip_id> --analyze-only` が
`output/clips/<clip_id>/regenerate_prompt.md` に自動生成します。

---

次のBlender Pythonスクリプトがエラーになりました。
このクリップだけを修正してください。他のクリップや共通ライブラリは変更しないでください。

## エラー
- 種類: （render_log.json の error.type）
- メッセージ: （error.message）
- 該当箇所: （生成コードの行番号）
- Blender: （バージョン）

## 守ること
- 字幕（SUBTITLES）の文面と時刻は変えない
- 共通処理は blender/lib/edu_lib.py の関数を使う
- 外部通信・ファイル削除などの処理を入れない
- 修正後のスクリプト全体を出力する

## 現在のスクリプト
（generated/clips/clip_XXX.py の全文）
