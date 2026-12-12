# Render output

レンダリングした動画の保存先です。容量が大きいため、動画ファイルは原則Git管理対象外です。

- `clips/`：クリップごとの .blend / .mp4 / .srt、レンダリングログ
- `final/`：結合済みの最終MP4・SRTとマニフェスト
- `inspection/`：代表フレーム、コンタクトシート、改善事項シート
- `narration/`：ナレーション原稿と音声ファイル
- `plan/`：中間JSONから生成した構成案・字幕案・コード雛形

入力は `input/`（求人文章 `source.txt`、中間JSON `job_posting.json`、
複数求人用 `jobs/`）に置きます。
