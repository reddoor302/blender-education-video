# 補助スクリプト

このフォルダのPythonファイルは、教材の取り込みや進捗管理を補助するためのツールです。Blender動画そのものを生成するメイン処理ではありません。

- `text_ingest.py`：UTF-8のプレーンテキストを見出し・段落単位で分割し、チャンクと進捗マニフェストを作成します。Python標準ライブラリのみ使用します。
- `save_chunk_analysis.py`：ChatGPTが作成したチャンク分析JSONを検証・保存し、マニフェストの進捗状態を更新します。分析結果を保管するための補助ツールであり、JSONをBlenderに渡して動画を生成する機能ではありません。

台本・字幕・シーン計画などの制作データは `script/`、ChatGPTが生成したクリップ別Blender Pythonコードは `generated/clips/` に保存します。

実行方法は `docs/text_ingest_guide.md` と `docs/chunk_analysis_guide.md` を参照してください。
