# MVPの使い方（Windows / Blender）

## 1. 必要なもの

- Windows 10 / 11
- Blender 5.3を第一候補として動作確認（API差に応じて調整）
- GitHubから取得したプロジェクト一式

このMVPはBlenderに同梱されているPythonと標準ライブラリを使用します。追加パッケージは原則不要です。

## 2. フォルダ構成

\`\`\`text
json-education-video/
  config/render_settings.json
  content/json-basics/lesson.json
  blender/render_lesson.py
  output/
\`\`\`

## 3. プレビュー動画の生成

PowerShellでプロジェクトのルートフォルダに移動して実行します。

\`\`\`powershell
blender -b -P blender/render_lesson.py -- --lesson content/json-basics/lesson.json --preview
\`\`\`

BlenderコマンドにPATHが通っていない場合は、Blender実行ファイルのフルパスを指定します。

\`\`\`powershell
& "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b -P blender/render_lesson.py -- --lesson content/json-basics/lesson.json --preview
\`\`\`

出力先は output/json-basics-preview.mp4 です。同じ場所に確認用の.blendファイルも保存します。

## 4. 本番品質で生成

\`\`\`powershell
blender -b -P blender/render_lesson.py -- --lesson content/json-basics/lesson.json --full
\`\`\`

config/render_settings.jsonで解像度、FPS、フォント、出力先を変更できます。

## 5. 日本語フォント

初期設定ではWindowsのMeiryo、游ゴシック、MSゴシックなどを順に探します。日本語が表示されない場合は、PCに実在するフォントファイルのフルパスをfont_pathに指定してください。

例：
\`\`\`json
"font_path": "C:/Windows/Fonts/meiryo.ttc"
\`\`\`

## 6. 初期版の対応範囲と注意

- タイトル、文章解説、コード例、まとめをカード形式で表示します。
- 手順・箇条書きのitemsフィールドにも簡易対応します。
- プレビューでは各シーンの秒数を短縮し、低解像度で出力します。
- ナレーション原稿は画面に表示するだけで、音声ファイルの生成・合成はまだ行いません。
- 3Dキャラクター、複雑な図解、カメラワーク、字幕ファイル出力は次段階で追加します。
- Blenderのバージョンによってレンダーエンジンや動画出力APIに差があります。エラーが出たら、Blenderのバージョンとエラーログを共有してください。
