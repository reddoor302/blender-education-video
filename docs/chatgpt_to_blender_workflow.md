# ChatGPTからBlenderへ：Windows操作手順

## 1. 教材を分析する
1. ChatGPTに教材本文を貼り付ける。
2. `ai_prompts/01_content_analysis.md` の指示を使い、シーン設計を作る。
3. 内容・数値・作業順序・字幕を確認して確定する。

## 2. 素材カタログを準備する
1. `assets/asset_manifest.example.json` をコピーして `assets/asset_manifest.json` にする。
2. 実際にPCに保存した素材だけを登録する。
3. 素材ファイルのパス、Blender内オブジェクト名、出典、ライセンスを記録する。
4. ChatGPTにカタログを渡す。登録されていない素材を既存素材として指定しないよう依頼する。

## 3. Pythonコードを生成する
1. 確定したシーン設計と素材カタログをChatGPTに渡す。
2. `ai_prompts/02_blender_python_generation.md` の指示でコードを生成する。
3. コード全体を `generated/blender_script.py` にUTF-8で保存する。
4. 実行前にコードを確認する。特にファイル操作、外部コマンド、ネットワークアクセスがないか確認する。

## 4. Blenderでプレビューする
PowerShellでプロジェクトのルートフォルダに移動し、次を実行する。

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P blender/run_generated_script.py -- --script generated/blender_script.py --preview
```

出力された `.blend` とMP4は `output/` に保存される。実行ラッパーはPythonコードを隔離実行するサンドボックスではないため、未確認コードを実行しない。

## 5. Blender画面で開く
```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" output/lesson-preview.blend
```

GUIで再生する場合はタイムラインの再生ボタンを押す。MP4はWindowsの動画プレイヤーで確認する。

## 6. 修正する
ChatGPTに以下を渡す。
- 生成したPythonコード
- エラー全文（エラーがある場合）
- 問題が起きたフレームやシーン
- Blender画面のスクリーンショット
- 直したい内容

修正版コードを再保存して再実行する。
