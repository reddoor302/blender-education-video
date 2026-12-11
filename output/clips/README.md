# クリップ単位のレンダリング成果物

Blenderで個別にレンダリングしたクリップごとの成果物を保存します。

## 推奨構成
- `clip_001/clip_001.blend`
- `clip_001/clip_001.mp4`
- `clip_001/clip_001.srt`
- `clip_001/render.log`（必要な場合）

クリップ番号は `script/clips/`、`generated/clips/`、結合用マニフェスト間で統一します。動画・Blendファイルなど大容量の成果物は、必要に応じてGit管理対象外にします。
