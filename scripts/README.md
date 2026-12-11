# 補助スクリプト

このフォルダのPythonファイルは、教材の取り込みや進捗管理を補助するためのツールです。Blender動画そのものを生成するメイン処理ではありません。

- `text_ingest.py`：UTF-8のプレーンテキストを見出し・段落単位で分割し、チャンクと進捗マニフェストを作成します。Python標準ライブラリのみ使用します。
- `save_chunk_analysis.py`：ChatGPTが作成したチャンク分析JSONを検証・保存し、マニフェストの進捗状態を更新します。分析結果を保管するための補助ツールであり、JSONをBlenderに渡して動画を生成する機能ではありません。

- `clip_manifest.py`：クリップの順番・依存関係・尺・状態を管理するマニフェストの作成・検証・進捗確認を行います。
- `make_subtitles.py`：字幕JSONからSRTを生成し、マニフェストに従って最終SRTの時刻を補正・結合します。
- `join_clips.py`：マニフェストの順番でクリップMP4をFFmpegで結合し、最終SRTも生成します（`--dry-run` で手順確認）。

- `asset_catalog.py`：素材カタログの検証・一覧・登録と、素材ファイルの不足確認を行います。

- `quality_check.py`：マニフェスト・字幕・生成コードの安全性・素材ライセンスをまとめて検査します。

- `render_clip.py`：クリップ単位のレンダリング、失敗ログ解析、再生成用プロンプト作成を行います。

台本・字幕・シーン計画などの制作データは `script/`、ChatGPTが生成したクリップ別Blender Pythonコードは `generated/clips/` に保存します。

実行方法は `docs/text_ingest_guide.md` と `docs/chunk_analysis_guide.md` を参照してください。
