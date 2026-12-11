# ChatGPT × Blender 教育動画制作システム

教材の文章・資料をChatGPTで分析し、ChatGPTが生成したBlender Pythonスクリプトを自分のWindows PC上のBlenderで実行して、ローポリ風の3D教育動画を制作するプロジェクトです。

## 正式な開発方針

- **AIによる教材理解・シーン設計・Pythonコード生成：ChatGPT**
- **3Dシーン構築・アニメーション・レンダリング：Blender 5.3.1（当面の開発基準）**
- **制作方式：ChatGPTが生成したPythonコードをファイルとして保存し、Blenderで実行**
- **素材：無料配布素材・自作素材・AI生成素材に対応**
- **標準ビジュアル：添付参考画像のような明るいローポリ調、俯瞰図、人物シーン、設備、説明ラベル、年代カード、字幕**
- **素材本体：ローカルPCに保存。GitHubには素材カタログ・ライセンス・利用方法を保存**
- **成果物：.blend と MP4（H.264）**
- 将来、必要性を確認してからAI API連携やWebサービス化を検討する。初期版では自動AI接続を作らない。

## 制作フロー

1. ChatGPTに教材文章・求人情報・マニュアル・学習資料を渡す。
2. ChatGPTが内容を整理し、映像構成・シーン・カメラ・必要素材を設計する。
3. ChatGPTが素材カタログを参照し、Blender Pythonスクリプトを生成する。
4. 生成コードを `generated/blender_script.py` として保存する。
5. 利用者がコードを確認してから、Blenderで実行する。
6. Blenderでシーンを確認・修正し、.blend と MP4 を出力する。

## ディレクトリ

- `ai_prompts/`：ChatGPTに渡す分析・コード生成指示
- `input/`：教材の元文章・資料（ローカル保管を基本とする）
- `generated/`：ChatGPTが生成したBlender Pythonコードとシーン計画
- `blender/`：Blender実行ラッパー・共通Pythonライブラリ
- `assets/`：素材カタログ・ライセンス情報・導入ガイド。実素材はローカル保管
- `config/`：Blender・動画・テーマ設定
- `output/`：.blend・MP4等の出力（Git管理対象外）
- `docs/`：設計・操作手順・ライセンス・開発計画

## 最初の実行

プロジェクトのルートフォルダでPowerShellを開きます。

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P blender/run_generated_script.py -- --script generated/examples/data_center_scene.py --preview
```

Blenderのインストール先が異なる場合は、実際の `blender.exe` の場所に合わせてください。出力は `output/` です。

GUIで開いて確認する場合：

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" output/data-center-preview.blend
```

## 旧JSON教材レンダラー

`blender/render_lesson.py` は初期検証用の旧方式として残しています。現在の正式な制作フローはChatGPTがPythonコードを生成する方式です。

## 安全上の注意

Blender PythonはPC上で任意の処理を実行できる強い権限を持ちます。ChatGPTが生成したコードでも、実行前に内容を確認してください。出所不明のコード・アドオン・素材を無条件に実行しないでください。実素材のライセンス、商用利用条件、再配布条件を素材ごとに記録します。
