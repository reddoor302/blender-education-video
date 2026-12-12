# AI × Blender マニュアル動画制作システム

求人情報・作業手順・教材などの文章をAIで分析し、台本とシーン設計を作成します。AIが生成したBlender PythonスクリプトをWindows PC上のBlenderで実行し、ローポリ風の3Dマニュアル動画（MP4）を制作するシステムです。

## このシステムでできること

- 文章から作業手順・注意点・重要事項を整理する
- 長文を章・節・話題ごとに分割して、段階的に分析する
- 台本、シーン構成、字幕を作成する
- Blender Pythonスクリプトで3Dシーンとアニメーションを生成する
- クリップ単位でプレビュー・レンダリングし、最終動画にまとめる

## まず試す（最短手順）

既存の倉庫編サンプル（6クリップ・180秒）をそのまま描画・結合・検証できます。

```powershell
git clone https://github.com/reddoor302/blender-education-video.git
cd blender-education-video
python .\scripts\render_all.py --preview --blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
```

`--preview` を外すと1920×1080の本番レンダリングになります。
完成動画は `output/final/final.mp4`、字幕は `output/final/final.srt` です。

## 基本方針

- **入力**：UTF-8のプレーンテキスト（.txt）またはチャットに貼り付けた文章
- **PDF読込・OCR・画像文字認識**：対象外
- **文章分析・台本・シーン設計・コード生成**：AI（ChatGPTなど）
- **3D制作・アニメーション・レンダリング**：Blender 5.3.1を初期基準とする
- **3D表現**：シンプルな図形・アイコンを中心とした、明るく見やすいローポリ調
- **素材**：自作素材・利用条件を確認した無料素材・AI生成素材。素材本体はローカル管理し、カタログとライセンス情報を管理
- **成果物**：クリップごとの .blend/.mp4/.srt と、結合済みの最終MP4/SRT

## 求人文章から作る場合

求人文章はまず中間JSONに構造化します。`ai_prompts/04_job_analysis.md` の
プロンプトで `input/source.txt` を `input/job_posting.json` に変換し、
`python scripts/job_schema.py input/job_posting.json` で検証します。
各項目は原文の該当箇所（`source`）と、明記事実か推測か（`kind`）を持ちます。
原文にない作業は追加せず、分からない点は `unknowns` に残します。
検証に合格したJSONを人が確認・修正してから、台本・シーン設計へ進みます。
`python scripts/plan_clips.py` で、中間JSONからクリップ構成案
（概要→服装・持ち物→手順ごと→まとめ）・字幕案・マニフェスト案を
`output/plan/` に自動生成できます。既存ファイルは上書きしません。
`python scripts/generate_clip_code.py` で構成案から実行可能な
クリップコードの雛形も生成できます。演出は `blender/lib/edu_lib.py` の
共通動作部品（つかむ・袋に入れる・封をする・送り状を貼る・積み付ける・
台車を動かす等）を使って肉付けします（[共通動作部品](docs/motion_parts.md)）。
複数の求人は `input/jobs/*.json` に置いて `python scripts/plan_batch.py`
で一括処理できます。サンプルとして倉庫編（`input/job_posting.json`）と
オフィス家具搬入編（`input/jobs/office_furniture.json`）があります。

## 使い方

### 1. 動作環境を準備する

Windows PCに次のソフトウェアを用意します。

- Python 3
- Blender 5.3.1（初期基準）
- FFmpeg（動画結合などで使用する場合）

Blenderのインストール先が以下と異なる場合は、後述のコマンド内のパスを実際の場所に変更してください。

```text
C:\Program Files\Blender Foundation\Blender 5.3\blender.exe
```

### 2. リポジトリをPCに用意する

Gitで取得する場合：

```powershell
git clone https://github.com/reddoor302/blender-education-video.git
cd blender-education-video
```

ZIPでダウンロードした場合も、展開したプロジェクトのルートフォルダで以下の操作を行います。

### 3. 教材・作業手順の文章を準備する

文章をUTF-8形式のテキストファイルとして保存し、次の場所に置きます。

```text
input/source.txt
```

例：
- 倉庫での商品梱包・出荷作業の手順
- 店舗での開店・閉店作業
- 工場や物流現場の安全作業手順
- 新人研修用の教材

PDFや画像を直接読み込む機能はありません。必要な内容をテキストに変換してから使用してください。個人情報・機密情報・公開権限のない著作物をAIに送信しないよう注意してください。

### 4. 長文の場合は文章を分割する

PowerShellでプロジェクトのルートフォルダを開き、次を実行します。

```powershell
python .\scripts\text_ingest.py .\input\source.txt
```

初期設定では、文章を約7,000文字を目安にチャンク分割します。分割サイズを変更する場合：

```powershell
python .\scripts\text_ingest.py .\input\source.txt --target-chars 5000 --overlap-chars 300
```

実行後、主に次のファイルが作成されます。

```text
input/processed/
  manifest.json
  chunks/
    chunk_001.md
    chunk_002.md
    ...
```

`manifest.json` は分割状況や処理状態を管理するためのデータです。動画を生成するための入力形式ではありません。短い文章の場合は、分割せずに次のAI分析へ進んでも構いません。

詳しくは [テキスト教材の取り込み手順](docs/text_ingest_guide.md) を参照してください。

### 5. AIで内容を分析し、台本とシーン設計を作る

ChatGPTなどのAIに文章を渡し、リポジトリ内のプロンプトを使って段階的に作成します。

1. 長文の場合は `ai_prompts/00_long_document_analysis.md` を使い、全体構造と分割方針を確認する
2. 各チャンクまたは教材本文を `ai_prompts/01_content_analysis.md` の指示に沿って分析する
3. 作業の順番、数値、注意点、例外条件に誤りがないか確認する
4. 全体台本とクリップごとの台本を作成する
5. 台本に対応するシーン設計・字幕を作成し、内容を人が確認して確定する

AIの要約だけで手順を確定せず、重要な作業条件や安全上の注意は必ず原文と照合してください。

### 6. 素材カタログを準備する

既存素材を使う場合は、`assets/asset_manifest.example.json` を参考にして `assets/asset_manifest.json` を作成します。PCに実際に保存した素材だけを登録し、ファイルパス・出典・ライセンスなどを記録してください。

素材を使わず、Blenderの基本図形だけで作る場合は、この工程を簡略化できます。

### 7. Blender Pythonコードを生成する

確定した台本・シーン設計・必要な素材情報をAIに渡し、`ai_prompts/02_blender_python_generation.md` の指示に沿ってBlender Pythonコードを生成します。

生成コードはクリップごとにUTF-8で保存します。字幕は
`SUBTITLES = [(開始秒, 終了秒, "本文"), ...]` の形でコード内に持ち、
同じ内容を `script/subtitles/clip_001.json` にも保存します。
クリップの順番・尺・依存関係は `output/final/manifest.json` で管理します。

```text
generated/clips/clip_001.py
generated/clips/clip_002.py
...
```

**実行前に必ずコードを確認してください。** ファイル操作、外部コマンド、ネットワーク通信など、意図しない処理が含まれていないか確認します。

### 8. Blenderでプレビュー動画を作る

PowerShellでプロジェクトのルートフォルダを開き、次を実行します。

```powershell
python .\scripts\quality_check.py
python .\scripts\render_clip.py clip_001 --preview --blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
```

プレビューでは解像度を50%にしてレンダリングします。出力先は
`output/clips/clip_001/` で、次のファイルが作成されます。

```text
output/clips/clip_001/
  clip_001-preview.blend
  clip_001-preview.mp4
  render.log
  render_log.json
```

レンダリングに失敗した場合は、エラー解析と再生成用プロンプト
（`regenerate_prompt.md`）が自動で作成されます。

MP4をWindowsの動画プレイヤーで再生し、作業の順番・人物や道具の動き・字幕・カメラ位置などを確認します。Blender画面で確認する場合は、次のように.blendファイルを開きます。

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" output/clips/clip_001/clip_001-preview.blend
```

### 9. 修正して本番レンダリングする

問題があれば、生成したPythonコード、エラー全文、問題のフレームやスクリーンショットをAIに渡して修正します。修正版を保存したら、プレビューを再実行してください。

内容を確認できたら、`--preview` を外して本番レンダリングします。

```powershell
python .\scripts\render_clip.py clip_001 --blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
```

本番出力は `output/clips/` に保存されます。長い動画は、全体を一度に作るのではなく、クリップごとにコード生成・確認・レンダリングを繰り返します。

### 10. クリップを結合して完成動画にする

すべてのクリップの映像・音声・字幕を確認した後、マニフェストの順番で結合します。

```powershell
python .\scripts\join_clips.py --dry-run
python .\scripts\join_clips.py
```

最終動画と時刻補正済み字幕が `output/final/final.mp4` / `final.srt` に出力されます。
全クリップの描画から結合・検証までを一度に行う場合は `scripts/render_all.py` を使います。
完成動画の解像度・FPS・尺・音声・字幕時刻は `scripts/verify_final.py` で検証できます。

レンダリング設定（解像度・FPS・プレビュー倍率）は `config/render_settings.json` が単一の読み込み元です。
優先順位は「CLI引数 > config/render_settings.json > コード内既定値」です。
生成コードは実行前にAST安全検査（`scripts/code_safety.py`、許可importは `edu_lib` と `math` のみ）を受けます。
これは多層防御の一層でありサンドボックスではないため、実行前の人による確認も行ってください。
長編動画の制作・品質確認については、[長文動画制作仕様](docs/long_document_pipeline.md) を参照してください。

### 11. 映像を検査して改善事項をまとめる

```powershell
python .\scripts\extract_frames.py
python .\scripts\inspection_sheet.py --template
```

各クリップ中間時刻の代表フレームとコンタクトシート
（`output/inspection/contact_sheet.png`）が出力されます。確認結果を
`output/inspection/inspection.json` に記録し（観点は
`ai_prompts/05_visual_inspection.md`）、
`python .\scripts\inspection_sheet.py` を実行すると改善事項シート
（`output/inspection/improvements.csv` / `.md`）ができます。
不合格のクリップだけを修正・再描画・再検査します。

### 12. ナレーションを付ける（任意）

```powershell
pip install edge-tts
python .\scripts\make_narration.py --tts
python .\scripts\mix_narration.py
```

字幕からナレーション原稿と音声を生成し、完成動画に合成して
`output/final/final_narrated.mp4` を出力します。字幕は
`make_subtitles.py --format vtt` でWebVTT形式でも出力できます。

## 主要フォルダ

- `ai_prompts/`：教材分析・台本作成・Blender Pythonコード生成用プロンプト
- `input/`：元のテキスト教材、分割済みチャンク、進捗管理データ
- `script/`：全体構成・台本・クリップ別台本・シーン計画・字幕
- `generated/clips/`：クリップごとに生成したBlender Pythonコードの保存先
- `generated/`：Blenderで実行する生成コード
- `blender/`：実行ラッパー・共通ライブラリ
- `assets/`：素材カタログ・ライセンス情報・ローカル素材
- `output/clips/`：個別クリップの .blend/.mp4/.srt
- `output/final/`：結合済み最終MP4/SRT・結合マニフェスト
- `docs/`：設計・操作手順・品質基準
- `scripts/`：テキスト分割など制作工程を補助するPythonツール

※ `script/` は台本などの制作データ、`scripts/` は補助ツールのプログラムです。役割が異なります。

## JSONデータの扱い

JSONは、チャンクの進捗管理、分析結果の保存、素材カタログ、クリップ管理などの補助用途に使用します。動画生成の入力・実行はBlender Pythonスクリプトで行います。


## 安全上の注意

Blender PythonスクリプトはPC上で通常のPythonコードとして実行されます。実行ラッパーはサンドボックスではありません。AIが生成したコードを確認せずに実行しないでください。素材の利用条件・ライセンス、教材に含まれる個人情報や機密情報の取り扱いにも注意してください。

## 動作確認状況（2026-12-12更新）

### 実行環境
- OS：Windows
- Python：3.13.7
- Blender：5.3.1
- FFmpeg：2026-12-10 build

### テスト結果
- Pythonユニットテスト：29件成功
- Blenderスクリプト実行：成功
- MP4動画出力：成功
- MP4動画再生：成功
- 1920×1080・30FPS本番レンダリング（6クリップ連続生成と結合）：成功（2026-12-12確認）

### Blenderプレビュー出力
- 解像度：本番1920×1080の50%（960×540）
- 出力形式：MP4

### 備考
プレビュー動画の生成・再生に加え、1920×1080の本番レンダリングと結合を確認済み。

## ドキュメント

- [システム構成](docs/system_architecture.md)
- [開発計画](docs/development_plan.md)
- [テキスト教材の取り込み手順](docs/text_ingest_guide.md)
- [ChatGPTからBlenderへの操作手順](docs/chatgpt_to_blender_workflow.md)
- [共通動作部品](docs/motion_parts.md)
- [素材ライブラリ](docs/asset_library.md)
- [品質チェック](docs/quality_check_guide.md)
- [ジャンル横断テスト報告](docs/genre_test_report.md)
