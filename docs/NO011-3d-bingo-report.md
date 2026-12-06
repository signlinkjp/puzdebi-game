# No.011 — ビンゴカード＆抽選ボールの3D化（Three.js）

2026-12-06 / ブランチ `feat/puzdebi-bingo-3d` / 基点 `main`（Build 4・`6dfd5ee`）/
TestFlight は発火していない（`CURRENT_PROJECT_VERSION = 4` のまま）。

## ねらい

パズル盤面・操作UI・設定・ホームは2Dのまま一切変えず、プレイ画面上部の
「ビンゴカード（5×5）＋抽選ボール」だけを Three.js の立体表現に置き換える。
外部通信ゼロ・`file://`（WKWebView のローカル読み込み）で動く単一HTMLを維持する。

## 構成

- `tools/three147.min.js` — three.js r147 の UMD ビルド（MIT、無改変）。CDNは使わず
  `tools/build-3d.py` が `Puzdebi/www/index.html` に**インライン埋め込み**する。
- `tools/bingo3d.js` — 3Dステージ本体（読める形のソース。ビルド時にインライン化）。
- `tools/build-3d.py` — CSSブロック・three・`bingo3d.js`・`renderSide()` の同期フックを
  組み込んで `index.html` を再生成する（二重実行は拒否。再実行は `git checkout` してから）。
- `tools/make-demo.py` — 動作確認用に `window.TEST` を露出したコピーを `.work/demo/` に作る
  （**製品ファイルではない**。スクショ生成と `tests/browser-3d.py` の状態試験だけに使う）。

### 2Dを壊さないための仕組み

- 元の `#card`（25マス＋BINGO見出し）と `#ball` は DOM にそのまま残す。3Dが初期化できた
  ときだけ `body.pb3d-on` を付け、CSSで「文字と背景を透明化」する（レイアウト・
  スクリーンリーダー用のテキスト・既存テストは無傷）。
- 3Dは `.side` の中に重ねた2枚の `<canvas>`（`pointer-events:none`、`aria-hidden`）。
  `#card`／`#ball` の実測矩形にぴったり合わせ、`ResizeObserver` で追従する。
  **パズル盤面には一切重ならない**（後述の自動試験で全サイズ検証）。
- ゲーム本体への変更は `renderSide()` 末尾の1行だけ:
  `try{if(window.PB3D)window.PB3D.sync(s);else window.__pb3dLast=s}catch(e){}`。
  状態（card / drawn / awarded / last / pending / reduced / stage）を受け取るだけで、
  ゲーム進行のロジックには触れない。
- WebGL が無い環境では `webglAvailable()` の事前判定で何も初期化しない。
  → 例外もコンソールエラーも出さず、元の2Dカード・2Dボールがそのまま表示される。

## 3D表現

| 要素 | 内容 |
|---|---|
| ボード | 角丸の額縁（金色）＋アイボリーの面。奥へ約17°傾け、弱いパースを付けた5×5ボード |
| 見出し | B/I/N/G/O の5球（列色）を立体球＋白ラベルで配置、ゆっくり上下に浮遊 |
| マス | 白い角丸タイル（押し出し・ベベル）。数字は列色（B=ピンク／I=青／N=緑／G=橙／O=紫）、中央はFREE |
| チップ | 抽選で当たったマスに、列色の角丸チップが上から**ポンッと落ちてバウンド**して乗る。
  直前の抽選マスは金色のリングが脈打つ |
| リーチ | あと1マスで揃うラインの未開封マスに、金色の角丸アウトラインが点滅 |
| ビンゴ | 揃ったラインのチップが金色に変わり、ラインに沿って柔らかい光が走る。盤面全体が一瞬発光 |
| 抽選ボール | 抽選中は球が浮いて回転（前回の番号ラベルは常にカメラ正対で読める）。抽選結果が出ると
  上から落下→2回バウンド→着地でリングバースト＋スパークル。ボール色は列色（B〜O） |
| カード配り | 新しいカードは左上から順に、少し浮いた状態から着地するステップアニメーション |
| 省電力 | 設定／プライバシー／アプリ情報のダイアログ表示中は描画を止める。`document.hidden` 中も停止。
  「演出を減らす」設定では浮遊・回転・跳ねを止め、状態変化だけ即時反映 |

レンダラは2つ（ボード用・ボール用）で、それぞれ DPR 上限2。マテリアルは
`ColorManagement.legacyMode = false` で sRGB 管理し、UIのパステル調と揃えた。

## レスポンシブ（実測）

| 画面 | ボードcanvas | 2DカードDOM | パズル盤面との重なり |
|---|---|---|---|
| 320×568 | 174×180 | 172×178 | なし |
| 375×667 | 189×186 | 185×182 | なし |
| 390×844 | 195×191 | 191×187 | なし |
| 430×932 | 217×210 | 213×206 | なし |
| 844×390（横） | 194×164 | 190×160 | なし |

縦画面はNo.010の「ビンゴ欄が盤面上」、横画面は従来の左右2カラムのまま。
canvas は各枠＋2px の余白だけを持ち、`#card` の下のパズルには侵入しない。

## 検証（Linux / Chromium headless、SwiftShader）

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（5,126 assertions） |
| `node tests/test-app-vm.cjs` | PASS（No.009/No.010 回帰含む） |
| `node tests/test-reload.cjs` | PASS |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `tests/browser-3d.py`（HTTP＋`file://`、5サイズ） | **152 checks PASS / 0 FAIL** |
| `tools/release-gate.sh`（Release相当） | PASS（承認ハッシュ一致） |

`tests/browser-3d.py` の主な検査項目:

- HTTP / `file://` の両方で console error 0・pageerror 0・failed request 0
- `PB3D` 初期化、canvas 2枚、`#card`／`#ball` と±4px以内で一致、パズルと非重複
- DOM の25マス＋FREEが残る（スクリーンリーダー）／2D数字は透明で描画されない
- 3D canvas が2Dカードと異なる画素を描く（画面比較）
- デモコピーで 9マス＋FREE のチップ、リーチ点滅、ライン金色化、ボール落下、エラー0
- GAME OVER 後に描画ループが自然停止
- WebGL を無効化 → ステージOFF・2Dカード表示・エラー0

## 既知の制約・未確認

- **iPhone実機 / WKWebView は未検証**（この環境にMac・実機なし）。WebGL・`file://`・
  `ResizeObserver`・`performance.now()` はいずれも iOS 15+ の標準機能で、外部参照は無い。
  WebKit のヘッドレスは依存ライブラリ不足で起動できなかったため、`file://` は Chromium で確認した。
- 3D描画中のGPU負荷・発熱・バッテリーは実機で要確認。SwiftShader ではフレームレートが低く、
  その環境でも破綻しないようボール落下などは**時間基準**（フレーム非依存）で実装した。
- ビンゴボードの数字は2D時代よりわずかに小さい（5×5＋傾きのため）。可読性は維持しているが、
  実機での見え方は要目視。
- `CURRENT_PROJECT_VERSION` は 4 のまま（TestFlight未発火）。配布する場合はビルド番号を進めること。

## 再ビルド

```
git checkout -- Puzdebi/www/index.html
python3 tools/build-3d.py      # tools/bingo3d.js を編集したとき
shasum -a 256 Puzdebi/www/index.html | awk '{print $1}' > release-approved.sha256
```

## スクリーンショット

`downloads/puzdebi-3d-preview/` に12枚（ホーム／通常プレイ／抽選中／ビンゴ演出／
ボード拡大／SE・Pro Max・横画面／WebGLなしフォールバック）。
