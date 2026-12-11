# 補助スクリプト

- `text_ingest.py`：UTF-8のプレーンテキストを見出し・段落単位で分割し、チャンクと進捗マニフェストを作成します。Python標準ライブラリのみ使用します。
- `save_chunk_analysis.py`：ChatGPTが作成した1チャンク分の分析JSONを検証・保存し、マニフェストの進捗状態を更新します。Python標準ライブラリのみ使用します。

実行方法は `docs/text_ingest_guide.md` と `docs/chunk_analysis_guide.md` を参照してください。
