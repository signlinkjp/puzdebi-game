# No.013 — パズデビ 7点一括改修（3D拡大・ポップ字体・バイブ・ライフ10等）

2026-12-07 / ブランチ `feat/puzdebi-bingo-3d` / 基点 `main`（Build 4・`6dfd5ee`）/
**TestFlight は発火していない**（`CURRENT_PROJECT_VERSION = 4` のまま）。

## 1. 取り込んだリモート2ブランチ

`index.html` は3.8MBの1行ミニファイのため通常のマージは行単位で衝突する。
「ブランチ側ファイルを採用 → `tools/build-3d.py` で3Dステージを再注入」で解決し、
巨大行を手作業で編集していない。マージコミットは両方の親を持つ。

| ブランチ | 取り込んだ内容 | マージ |
|---|---|---|
| `origin/feat/puzdebi-no011-perfect-celebration` | 全12LINE追加点 **200,000点**、演出中に「当たりカード」5×5パネル（成立マス・新規ラインの黄色・金色ライン）と新規成立ライン名、`winSnapshot` の保存とリロード復元、演出 **5700/4300ms** | `4d13c94` |
| `origin/fix/puzdebi-no012-life10-flat-bingo` | 通常ライフ **10**（練習は無制限・既存セーブは10にクランプ）、1LINE=**10,000点固定**＋全12LINEで **30,000点**（1カード最大150,000点）、JA/ENの遊び方・HUD文言、No.012回帰テスト | `e92f00f` |

`main`（Build 4）は触っていない。

## 2. 7項目の変更

### ① 5色球 B/I/N/G/O の文字を拡大・くっきり
`tools/bingo3d.js`
- 球半径 0.122 → **0.16**（+31%）。
- 球面に **白い印刷面**（半径 0.134、直径 0.268）を置き、その上に列色の濃い文字（例 B=#7d0f33）を描く。
  白地×濃色で読み分けが確実。文字は白フチ（外周ハロー）付き。
- 文字テクスチャ 86px → **170px**（192px四方、正方形にして歪みを排除）。
  板上の文字の実寸 0.078 → **0.168 単位（2.15倍）**。タイル数字（0.176）と同等の大きさ。
- 球・印刷面・文字が一緒に浮遊するよう修正（以前は球だけ動いていた）。
- 検証用に `PB3D.headMetrics()`（文字インクの実測）を追加。

### ② ビンゴカード拡大＋上部の余白活用
`tools/build-3d.py` の `pb3d-stage` CSS（3D時のみ）
- カードを **1行目（AUTO BINGO と同じ行）から**開始し、右側の空き帯をなくした。
- カード列を広げ、`#carryInfo`／`#history` は**下の全幅行**へ移動（3D時のみ。2Dフォールバックは従来どおり）。
- 抽選BOX（球＋前回/カード情報）は縦積み・中央寄せにして狭い列でも読めるようにした。
- 実測（CSS px）:

| 画面 | カード 変更前 → 変更後 | 面積 |
|---|---|---|
| 390×844 | 191×187 → **216×210** | +27% |
| 375×667 | 185×182 → **209×205** | +27% |
| 430×932 | 213×206 → **240×234** | +33% |
| 320×568 | 156×156 → **176×173** | +25% |
| 844×390（横） | 194×164 → **213×177** | +19% |

パズル盤面との重なりは全サイズで0（自動試験で検証）。MANUAL時のSTARTボタンとも非重複。

### ③ 左下の説明文字（1/3回・11穴・KEEP CLEAR!!）の視認性
`#carryInfo` を淡黄文字から**バッジ**へ:
- 文字色 `#ffe39a` → **`#6a3a00`**、背景 `#fff8d8→#ffe6a2` の角丸バッジ（999px）、枠 `#dda93c`、11px。
- コントラスト比 **1.19:1 → 7.7:1**（クリーム背景に対して）。
- 全幅行に置いたため「次回引き継ぎ 5穴以上」等が1行に収まる（320幅では2行）。

### ④ 全体フォントのポップ化（オフライン維持）
- `--rounded` を拡張: `ui-rounded, Hiragino Maru Gothic ProN, Hiragino Maru Gothic Pro, ヒラギノ丸ゴ ProN W4, YuGothic, Yu Gothic, M PLUS Rounded 1c, Rounded Mplus 1c, Arial Rounded MT Bold, Hiragino Sans, Noto Sans JP, system-ui`。
- 本文 weight 800・字間 0.012em、見出し/通知/抽選ステータスは weight 1000＋字間調整。
- Webフォント無し（`@font-face` も外部参照も追加していない）。`file://` のまま。

### ⑤ パズルブロックの字体を大きくポップに
- `.tile` の文字サイズ: 390幅 **23.4px → 28.9px**、375 **22.5→26.3**、430 **25.8→31.8**、320 **19.2→22.4**、横 **19.1→24.2**。
- 白いアウトライン（`-webkit-text-stroke: 1px` + `paint-order: stroke fill`）＋二段のドロップシャドウで立体感。

### ⑥ バイブ（実機iOS対応）
Web（`index.html` 内、`tools/build-3d.py` のパッチ）:
- `function haptic(kind)`: 設定OFFなら何もしない → `window.webkit.messageHandlers.haptic.postMessage(kind)`（WKWebView）→ 無ければ `navigator.vibrate(パターン)` にフォールバック。
- 呼び出し箇所: ブロックをタップ（light）／交換成立（light）／連鎖（2–3=medium, 4以上=heavy）／爆弾・クロス（medium）／ビンゴ成立（success）／交換ミス（error）／ゲーム終了（error）。
- 設定画面に「バイブ / Vibration」トグル（説明文つき）を追加。`puzdebi-ui-preferences-v1` に `vibrate` として保存し、他の設定と同じくモード共通。

| kind | ネイティブ | navigator.vibrate |
|---|---|---|
| light | `UIImpactFeedbackGenerator(.light)` | `[10]` |
| medium | `.medium` | `[22]` |
| heavy | `.heavy` | `[40]` |
| success | `UINotificationFeedbackGenerator(.success)` | `[14,45,26]` |
| error | `.error` | `[36,55,36]` |

iOS（`Puzdebi/PuzdebiApp.swift`、1ファイル完結・pbxproj変更なし）:
- `final class HapticBridge: NSObject, WKScriptMessageHandler`（`handlerName = "haptic"`）。
- `config.userContentController.add(context.coordinator.haptics, name: HapticBridge.handlerName)` で登録。
  Coordinator が `let haptics = HapticBridge()` を保持するためメッセージハンドラが解放されない。
- `userContentController(_:didReceive:)` で kind を振り分け。`prepare()` を挟んで遅延を抑える。

### ⑦ ライフ10等の統合とテスト更新
- 上記のマージのとおり。No.012の回帰テスト（`life 10` クランプ、フラット得点の決定論ケース）をそのまま取り込み、No.013の追加試験を足して全PASS。

## 3. ビルドツール

- `tools/build-3d.py` — **冪等化**。生成物（`pb13-pop`／`pb3d-stage`／`three-r147`／`bingo3d`／renderSideフック／No.013パッチ）をいったん全て取り除いてから再適用する。何度実行しても同じSHAになる（実測で一致）。取り除いた結果は上流のNo.012ファイルと**バイト一致**することも確認済み。
- `tools/build-bundle.py` — 新規。`Puzdebi/www/index.html` が build-3d.py の出力そのものか（再現性）、3D・音声・エンジンがインラインされているか、外部参照（`src="http`／`href="http`／`url(http`／`@import`／data以外の`<link>`）が無いか、wwwが単一ファイルかを監査し、JSONレポートを出す。

## 4. 検証（Linux / Node 22.14 / Chromium headless, SwiftShader）

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（9,468 assertions・乱数ループのため回ごとに多少増減） |
| `node tests/test-app-vm.cjs` | PASS（No.009/No.010/No.012 回帰含む） |
| `node tests/test-reload.cjs` | PASS（No.012 のライフ10クランプ含む） |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `python3 tests/browser-3d.py`（HTTP＋`file://`×5サイズ＋デモ＋バイブ＋ソース整合） | **355 checks PASS / 0 FAIL** |
| `python3 tools/build-bundle.py` | PASS（reproducible・外部参照0） |
| `swiftc -parse Puzdebi/PuzdebiApp.swift`（Swift 6.0.3, Linux） | 構文エラー0 |
| `tools/release-gate.sh`（Release相当） | PASS（承認ハッシュ一致） |

`tests/browser-3d.py` の No.013 追加分:
- カードがAUTO BINGO行から始まり拡大されている（サイズ下限・重なり0を全サイズで）
- `PB3D.headMetrics()` の文字インク ≥0.15単位／170px／球半径 ≥0.15／白面 ≥0.24
- パズル文字 ≥26px（縦・375以上）・1pxアウトライン・丸ゴシックのフォントスタック
- `#carryInfo` の文字輝度 ≤0.12・バッジ背景・角丸・11px
- 設定のバイブ トグル（既定ON・説明文・JA/EN）
- バイブ実挙動: OFFで無音 → ONで `haptic` ハンドラに `light` → ビンゴで `success` → 終了で `error` → リロード後も設定保持。ネイティブハンドラが無い場合は `navigator.vibrate` に `[10]`／`[14,45,26]`。
- ソース整合: Swift側 `WKScriptMessageHandler`・`name: "haptic"`・登録行・両ジェネレータ、Web側の `messageHandlers.haptic`／`navigator.vibrate`／`id="vibrate"`／`vibrate:s.vibrate`。

## 5. スクリーンショット

`downloads/puzdebi-3d-preview-v2/`（13枚＋MANUAL 2枚）
`01-home-390x844` / `02-play-390x844` / `03-carry-note-zoom` / `04-bingo-card-zoom`（3x・5色球）/ `05-puzzle-letters-zoom` / `06-settings-vibration-390x844` / `07-settings-vibration-en-390x844` / `08-bingo-line-zoom` / `09-bingo-celebration-390x844`（当たりカードパネル）/ `10-play-375x667` / `11-play-430x932` / `12-play-landscape-844x390` / `13-no-webgl-fallback-390x844` / `14-manual-mode-390` / `14-manual-mode-land`

## 6. 既知の制約・未確認

- **iPhone実機／WKWebViewは未検証**（Mac・実機なし）。SwiftはLinuxの `swiftc -parse` による構文確認のみで、iOS SDKでの型チェック・ビルドは未実施。
- 実機のバイブは `UIImpactFeedbackGenerator` の強さ・体感が未確認（Simulatorでは鳴らない）。端末の「システムの触覚」設定に従う。
- 3D描画のGPU負荷・発熱・バッテリーは実機で要確認。
- 縦画面では左列（待機クレジット／抽選BOX）が以前より細くなる（138px@390）。抽選BOXを縦積みにして文字切れは避けているが、実機での見え方は要目視。
- スクリーンショットはChromium（SwiftShader）描画。WebKitの描画差は未確認。
- `CURRENT_PROJECT_VERSION` は 4 のまま（TestFlight未発火）。
