# 素材ライブラリの使い方

素材本体は `assets/local/` に置き（Git管理外）、
カタログとライセンス・出典情報は `assets/asset_manifest.json` で
Git管理します。

## 素材を登録する

1. 素材ファイルを `assets/local/` のカテゴリ別フォルダに置く
   （例：`assets/local/characters/worker.blend`）
2. カタログに登録する

```powershell
python .\scripts\asset_catalog.py add --id worker_01 --category character `
  --file characters/worker.blend --blend-object Worker `
  --license CC0 --source-url https://example.com/worker `
  --author "作者名" --commercial-use 可 --modification 可 `
  --redistribution 不可 --attribution "クレジット表記"
```

3. 検証する

```powershell
python .\scripts\asset_catalog.py validate
python .\scripts\asset_catalog.py check-files
python .\scripts\asset_catalog.py list
```

## Blenderコードから読み込む

```python
import edu_lib as edu

worker = edu.load_asset("worker_01", loc=(-3, 0, 0))
tree = edu.load_asset("builtin_tree", loc=(4, 2, 0), scale=1.2)
```

対応形式は `procedural`（edu_libの簡易形状）、`blend`
（オブジェクトとアクションをappend）、`glb`/`gltf`、`fbx`、`obj` です。
人物アニメーションは、素材Blendファイル内のアクションが
一緒に読み込まれます。

素材が無い場合は、まず `builtin_person` / `builtin_building` /
`builtin_tree` の簡易形状で代替し、後から差し替えてください。

## ライセンス管理のルール

- 「無料」と「自由に再配布できる」は別。動画利用・改変・商用利用・
  素材ファイルの再配布を分けて記録する
- 出典URL・作者・クレジット表記を必ず残す
- 条件が確認できない素材は登録しない（検証で未記入はエラーになる）
- 再配布が許可されていない素材本体をGitHubに上げない
  （`assets/local/.gitignore` で除外済み）

## 無料素材の候補

- Kenney：<https://kenney.nl/assets>
- Quaternius：<https://quaternius.com/>
- Poly Haven：<https://polyhaven.com/>
- Mixamo：<https://www.mixamo.com/>
- Sketchfab：<https://sketchfab.com/features/free-3d-models>
