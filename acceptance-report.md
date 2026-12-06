# PUZZLE de BINGO!! No.007 受入試験・TestFlight準備報告

対象: v0.3.0 FINAL RULES、採用済みの最初の調整版CSS。追加カード拡大版は採用していない。
試験日: 2026-12-05。検証環境: Linux / Node.js 24。Mac、Xcode、WebKit、iPhone実機は未使用。

## 判定
全36行（指示文の34項目と表の行数が不一致）。限定合格15、部分確認5、未検証16。**正式完成・Releaseビルド許可・TestFlight配布可能とは判定しない**。

|ID|項目|結果|
|---|---|---|
|A01|通常・練習開始|限定合格：静的確認・VM: 7×7で起動、比較設定なし|
|A02|練習で時間・ライフ0相当|限定合格：VM: 練習の時間・ライフ0相当で継続|
|A03|通常↔練習、再読み込み|部分確認：VM: モード切替で得点・記録分離。実ブラウザ再読み込みは未確認|
|B01|使用回1、穴4/5|限定合格：VM: 4穴交換、5穴継承|
|B02|使用回2、穴9/10|限定合格：VM: 9穴交換、10穴継承|
|B03|使用回1で8穴→使用回2で2穴追加|限定合格：VM: 累計8→10穴で3回目へ|
|B04|使用回1で12穴→使用回2で追加0|限定合格：VM: 累計12穴・追加0で3回目へ|
|B05|使用回3、23穴で終了|限定合格：VM: 3回目23穴で交換|
|B06|時間切れ・ライフ切れ|限定合格：VM: 時間・ライフ終了で同条件|
|B07|条件達成済みで任意リセット|限定合格：VM: quitで交換・保留破棄|
|B08|途中完全制覇→新カード|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|B09|交換直後の自然終了|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|B10|保留5＋進行中抽選で終了|限定合格：VM: 待機5と進行中球が終了時消失|
|B11|既成立LINEを継承|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|C01|LINE1〜12得点|限定合格：Engine: 1〜12ライン得点|
|C02|同時LINE成立|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|C03|完全制覇|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|D01|新規カード開始|限定合格：VM: 新規記録のみ更新|
|D02|継承カード開始|限定合格：VM: 継承記録のみ更新|
|D03|途中で完全制覇|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|D04|旧BEST・旧進行移行|部分確認：旧キー別領域への退避をコードで確認。旧実データ移行は未確認|
|E01|連鎖0〜5以上|限定合格：Engine/Survival: 回復計算|
|E02|0直前の操作受理・0以後の入力|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|E03|抽選確定時刻と終了同時|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|E04|設定・ヘルプ・背景化|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|E05|通常/軽量/OS動き軽減|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|E06|リロード・強制終了・途中演出|部分確認：VM: 期限0の再起動で一度だけ終了判定、連鎖ロック残り時間の保存。演出全体は未確認|
|E07|合法手なし・アイテムなし|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|F01|AUTO/MANUAL、STOP|部分確認：VM: 手動待機・抽選開始。6秒実時間とSTOP操作は未確認|
|F02|手動3アイテム|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|F03|保留上限|限定合格：EngineとVM: 保留5＋進行中1、終了時消失|
|F04|BGM/SE・背景復帰|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|F05|全画面演出|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|G01|iPhone相当縦横・小型|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|G02|WebKit/Safari実機|未検証：Mac/iPhoneまたは統合操作での実測が必要|
|G03|ZIP復元|部分確認：ZIPを展開しHTML・素材・テスト・Xcode参照を確認。Xcodeクリーンビルドは未確認|

## 実施検査と結果
- `node test-final.cjs`: Engine/Survival 5,000件以上成功（乱数ベースの回数は実行ごとに変動）。
- `node test-app-vm.cjs`: カード閾値、通常/練習分離、記録区分、保留、手動抽選、時間回復成功。
- `node test-reload.cjs`: 起動時の終了・引き継ぎ、抽選取消、演出ロック復元成功。
- 自己完結HTML: 外部href/src参照0件。アイコン1024×1024 RGB。Xcodeのwww資産参照とReleaseゲートを静的確認。
- Safari、WebKit、iPhone画面・タッチ、BGM/効果音の実再生、WKWebViewの永続保存とバックグラウンド動作、オフライン実機起動は未実施。

## 実装修正
採用レイアウトCSSを一度だけ挿入。保存値を通常/練習別に検証し、破損抽選の復元を抑制。180秒超の回復時間を再読込で保持。期限切れ起動時のカード終了判定。連鎖中ロックの残り時間保存。HTMLタイトルを0.3.0へ更新。ルール、得点、BGM音源、演出音源は変更していない。

## App Store Connect/署名
App Store Connectにサインインし、アプリ一覧で「PUZZLE de BINGO」「パズデビ」「BINGO」を検索したが、2026-12-05時点で一致する登録は見つからなかった。実Bundle ID・Team・署名証明書・既存Version/Buildは未確定。プロジェクトは仮Bundle ID `com.example.puzdebi`、Version 0.3.0、Build 1、署名Automatic。仮IDのままReleaseゲートは通らない。Mac/Xcodeが環境にないためArchive/IPA/署名は未実施。Appleには送信していない。

## 残課題
App Store Connectの新規アプリ登録、正式なBundle ID登録と署名設定が必要。既存作品には影響を与えない。
B08/B09/B11、C02/C03、D03、E02–E05、E06全演出、E07、F01実時間・STOP、F02、F04/F05、G01/G02などの統合・実機試験。特に音声、復帰、オフライン、画面見切れをMac/iPhoneで確認し、失敗を修正する。Releaseゲートの承認SHAは未生成。

## 発生費用
新しい有料サービス利用なし。確認できた追加支出0円。Apple Developer既存契約とActions枠の使用量は未確認。

---

# 追記：No.007 点検・TestFlight Build 1 準備（2026-12-05 23:35〜 / Pickle 点検）

対象は上記と同じ `Puzdebi/www/index.html`（**一切変更していない**）。

- SHA-256: `06947d75201c866dfb34e1cacc50ecd62274f9a20a17132ddf9db6a735271a45`
- 点検者: Pickle（相方の点検サブエージェント）。トモアキさんの「TestFlight へ上げれる準備」指示に基づく配布前の技術点検であり、ルール面の最終判断はご本人。
- 環境: Linux / Node.js 22.22.0 / Chromium（Playwright）。**Mac・Xcode・WebKit・iPhone 実機は引き続き未使用**。

## 再実行した試験（すべて PASS）

| コマンド | 結果 |
|---|---|
| `node tests/test-final.cjs` | `PASS 5117 core engine and survival assertions`（Engine・Survival・カード/抽選） |
| `node tests/test-app-vm.cjs` | 起動（7×7・49マス）、カード閾値 5/10 穴、練習の独立、記録区分、回復上限、手動抽選 PASS |
| `node tests/test-reload.cjs` | 期限0で引き継ぎ1回確定・保留破棄・連鎖ロック保持 PASS |

## 実ブラウザ点検（Chromium、JS エラー 0 / 失敗リクエスト 0）

| 画面 | サイズ | 結果 |
|---|---|---|
| オープニング → READY（NORMAL/PRACTICE 選択） | 390×844 | 表示・ボタン操作 OK |
| プレイ（通常・7×7・TIME 03:00・LIFE 15/15・カード 0/12 LINE） | 390×844 | 49マスの描画、タップ交換でライフ −1 まで動作 OK |
| 設定（演出軽減・BGM・効果音・抽選モード） | 390×844 | 表示 OK |
| 横向き 2 カラム | 844×390 | 崩れなし（下部はスクロール） |
| 小型 | 320×568 | 横はみ出しなし |

スクリーンショット: `downloads/puzdebi-preview/01-opening.png` 〜 `07-small-320.png`。
コンソールエラー 0、pageerror 0、requestfailed 0（外部参照そのものが 0 件。`http`/`fetch`/`WebSocket`/`StoreKit` の記述なし＝完全オフライン）。

## iOS 設定の点検と変更

- Bundle ID を仮 `com.example.puzdebi` → **`jp.signlink.Puzdebi`**（Debug/Release 両方）へ変更。ASC で 2026-12-05 に登録（id `FJ6C6CGP3U`、seed `TGBNH8WJV6`）。
- `INFOPLIST_KEY_ITSAppUsesNonExemptEncryption = NO` を追加（通信なし・独自暗号なしのため。TestFlight の輸出申告質問を不要にする）。
- アイコン: `AppIcon.png` 1024×1024・RGB（透過なし）を確認。
- `tools/release-gate.sh` に実行権限が付いていなかったため 755 に設定（そのままだと Release ビルドが `Permission denied` で落ちる）。
- **`release-approved.sha256` を作成**（上記 SHA-256）。点検対象そのものなので再ステージ時は自動で失効する。
- ゲート動作確認: Release＋`jp.signlink.Puzdebi` は通過、`com.example.puzdebi` は HOLD、Debug はスキップ。
- StoreKit/IAP 実装なし（課金なし）。Capacitor/`package.json` なし（ネイティブ WKWebView ラッパー）。

## 未確認（実機で要確認）

- WKWebView の `localStorage` 永続（再起動・強制終了後の進行復元）、バックグラウンド復帰時の時計停止、BGM/効果音の実再生、画面ロック、オフライン起動、セーフエリアと特大文字。
- 受入表の B08/B09/B11、C02/C03、D03、E02–E05、E06 全演出、E07、F01 実時間/STOP、F02、F04/F05、G01/G02。
- Xcode での Archive/署名（GitHub Actions の macOS ランナーで実行し、結果は CI のログと IPA で確認する）。

## 点検で見つけた未修正の指摘（判断はご本人）

- **アイコンの帯に「パスデビ」**（旧誤表記）が入っている。仕様書 00 の「基点の同一性」は「略称 パズデビ（パスデビは旧誤表記）」、§9 は「正式名称と略称『パズデビ』を全画面・資料・アイコンで統一」としている。アプリ内ヘッダーと表示名は「パズデビ」で正しい。アイコンの文字は絵に焼き込まれているため、直すならアイコン画像の作り直しが必要（アプリの動作には影響なし、60pt 表示ではほぼ読めない大きさ）。
- 同梱の favicon（index.html 内に data URI、144×144）も同じ絵で「パスデビ」。

---

# 追記：No.008 反映と TestFlight Build 2（2026-12-06）

対象は `Puzdebi/www/index.html`（v0.3.0 FINAL RULES、MARKETING_VERSION 0.3.0 / CURRENT_PROJECT_VERSION 2）。
届いた `PUZDEBI-No008-Fixes-*.zip` は**参考実装**（v0.2.3 レイアウトのHTMLと、それに厳密一致する場合だけ当てるパッチ）であり、README の指示どおり参考HTML自体は製品に入れず、**差分3点だけを現行v0.3.0へ手動で統合**した。入力HTMLは上書きせず、置換は6箇所すべて「現行ファイル内で1件だけ一致」を確認して適用（不一致なら停止する方式）。

- 新SHA-256: `2795553a71a5e9ba6889ed9520909b942d24fbf9de040777e2a52e1c77da81f6`
- `release-approved.sha256` を新SHAへ更新。`tools/release-gate.sh` は Release＋`jp.signlink.Puzdebi` で通過、旧HTML・仮Bundle ID では HOLD になることを再確認。

## 統合した3点

1. **設定からの終了**: ネイティブ `confirm()` を廃止し、設定ダイアログ内に「終了する」「キャンセル」を表示。キャンセルは設定を閉じず終了もしない。確定時だけ既存 `endRun('quit')` を1回呼び設定を閉じる。閉鎖・再表示時に確認UIを初期化。終了時のカード規則（NORMALの途中終了は新カード、PRACTICEは保存）は既存 `endRun` のまま変更していない。
2. **アイテム巻き込み消滅**: `Engine.activate` の消去範囲から他アイテムを除外する filter を削除。爆弾3×3／縦横ロケット7／CROSS最大13の全対象が通常ブロックと同じく消え、巻き込まれたアイテムは追加発動しない。範囲外は落下して残る。遊び方③の文言も新仕様へ更新。
3. **アイテム起点のBINGO加点**: 得点は既存 `resolve`/`rewards` の match frame 合計をそのまま `result.score` として1回だけ加算（二重加算なし）。表示として、アイテム使用時は各成立の通知に ` · +970pt` のような獲得点を出し、最後に `アイテムからBINGO!! +1,210pt` のトーストを表示。BEST・保存・連鎖回復・抽選権は通常処理のまま。

## 再実行した試験（すべて PASS）

| コマンド | 結果 |
|---|---|
| `node tests/test-final.cjs` | `PASS 5134 core engine and survival assertions` |
| `node tests/test-app-vm.cjs` | 起動・カード閾値5/10・通常/練習分離・記録区分・回復上限・手動抽選 PASS |
| `node tests/test-reload.cjs` | 期限0の引き継ぎ1回・保留破棄・連鎖ロック保持 PASS |
| `node tests/test-items.cjs`（新規） | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` — 4種×49位置×10回。消去範囲一致・範囲内アイテム消失・範囲外保持・追加発動なし・得点式・抽選権を検証 |

全スクリプトの `node --check` 合格。

## 実ブラウザ（Chromium / Playwright、390×844）

`work/puzdebi-no008/test_browser_no008.py`。JS エラー0、失敗リクエスト0。

| 確認 | 結果 |
|---|---|
| 起動→NORMAL開始→タップ交換 | 49マス描画・操作 OK |
| 設定→「ゲームを終了する」→キャンセル | 設定は開いたまま、確認UIが消え、終了しない |
| 再度→「終了する」 | 設定が閉じ、GAME OVER 表示 |
| アイテム盤面を保存状態に注入して再開 | 17・24（爆風内）が消え、33（範囲外ロケット）は残存。新規アイテム獲得も従来どおり |
| アイテム発動の表示 | 各成立 `BINGO!! · 6 COMBO · +970pt` / `2 CHAIN!! · +240pt`、合計トースト `アイテムからBINGO!! +1,210pt`（970+240=1210で1回だけ加算） |

スクリーンショット: `work/puzdebi-no008/shots/01-opening.png` 〜 `08-items-after.png`。

## 未確認（実機で要確認）

- iPhone実機／WKWebView での設定ダイアログ内ボタンの操作性、音、復帰、保存、オフライン起動。
- 受入表の残項目（B08/B09/B11、C02/C03、D03、E02–E05、E06全演出、E07、F01実時間/STOP、F02、F04/F05、G01/G02）。
- Xcode での Archive/署名は GitHub Actions の macOS ランナーで実行し、CI ログとIPAで確認する。
- アイコンの帯「パスデビ」は未修正（画像の作り直しが必要、動作影響なし）。

## 追記: No.009（ホーム画面・共有設定・JA/EN・オフライン情報）— 2026-12-06

対象: `feat/puzdebi-home-settings-no009`（`7ddf448`）を `main` へマージした `Puzdebi/www/index.html`。
検証環境: Linux / Node.js 22.22.0 / Chromium（Playwright、390×844 ビューポート、ヘッドレス）。Mac・Xcode・WebKit・iPhone実機は未使用。

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（5,101〜5,105 assertions、カード抽選の乱数で件数が変動） |
| `node tests/test-app-vm.cjs` | PASS（既存の状態遷移＋No.009 ホーム復帰・カード保持・言語永続・設定/情報画面） |
| `node tests/test-reload.cjs` | PASS |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |

実ブラウザ（`work/puzdebi-no009/test_browser_no009.py`、43チェック全PASS、JSエラー0・失敗リクエスト0）:
初回起動でホーム（`PUZZLE de BINGO!!` / NORMAL・PRACTICE / START! / 設定）、プレイ画面（49マス・時計進行）、設定画面（言語・演出・BGM・効果音・抽選モード・遊び方・プライバシー・アプリ情報・ゲーム終了してホームへ）、JA→EN 切替と再起動後の保持、プライバシー/アプリ情報から設定へ戻る、終了確認のキャンセル（時計は設定中停止のまま、閉じると再開）と確定（ホームへ戻る）、GAME OVER の「Play again」と「⌂ Home」（スコアとカードを保持したままホームへ）、英語時の横はみ出しなし。
No.008 回帰（`work/puzdebi-no009/test_no008_regression.py`）: アイテム爆風内の消失・範囲外の残存・アイテム起点BINGOの得点トースト、いずれも従来どおり。

No.009 の点検で見つけた2点を修正（挙動・レイアウトの他要素は不変）:
1. 設定画面の抽選モード `select` が幅不足で `AUTO` が `AUT` と切れていたため `flex:0 0 auto` を追加（`MANUAL` も全表示）。
2. 英語設定で起動したとき、プレイ欄上部の初期案内 `BINGOを作ろう！` が日本語のままだったため、言語キャプチャ対象に `#notice` を追加。

配布承認: 新しい SHA-256 `439c22036226c64e7cc8ebcfcdbaa5947ceaa93127e7aaf46033fe8c98f94f21` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 3`。

未確認（実機で要確認）: iPhone/WKWebView でのホーム復帰・設定・言語切替・音・セーフエリア・オフライン起動、Xcode Archive/署名（Actions で確認）、公開用プライバシーポリシーURLとサポート窓口（`docs/NO009-privacy-policy-draft.html` はドラフトのまま未公開）。

## 追記: No.010（ポップなホーム・ビンゴボイス・抽選結果表示・ライフ12・縦画面レイアウト）— 2026-12-06

対象: `feat/puzdebi-no010-pop-voice-life12`（`a904c5f`）を土台に `feat/puzdebi-no010-voice-layout-life12`（`370a8ec`）の縦画面レイアウトを取り込んだ `main` の `Puzdebi/www/index.html`。2本は親子ではなく別分岐のため、機能の和集合にした（詳細は `docs/NO010-implementation-report.md`）。
検証環境: Linux / Node.js 22.22.0 / Chromium（Playwright、ヘッドレス）。Mac・Xcode・WebKit・iPhone実機は未使用。

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（5,093 assertions） |
| `node tests/test-app-vm.cjs` | PASS（既存＋No.009 ホーム復帰・言語・設定、No.010 ライフ12のHUD/回復上限・抽選結果の残表示） |
| `node tests/test-reload.cjs` | PASS |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `tools/release-gate.sh`（Release相当） | PASS（承認ハッシュ一致） |

実ブラウザ（390×844・320×568・844×390・430×932、JSエラー0・失敗リクエスト0）:
- ホーム: ポップな背景＋BINGOボール、NORMAL/PRACTICE/START!/設定。全サイズでカードとボタンが画面内に収まる。
- プレイ: 縦画面はBINGO欄が盤面の上、横画面は従来の左右2カラム。HUDは `12/12`・練習は `∞`。
- 練習モードで連鎖→抽選まで実走し、`前回：N-41 ✓ 一致`、球の色（N）、一致マスの枠、`抽選：O-66 · N-41` を確認。MANUAL時もSTART/STOPとメモが重ならない。
- 設定の開閉と JA→EN→JA 切替（`BINGOを作ろう！` / `Make BINGO!`）を確認。
- 埋め込みビンゴボイスは `decodeAudioData` で 0.7399秒・44.1kHz・mono・peak 0.715 とデコード成功。

統合時に直した点:
1. 遊び方の「ライフは最大15」を日英とも12へ（`pop` 側の記述ゆれ）。
2. 2カラムのサイド欄で「抽選履歴」と「引き継ぎメモ」が同じ行で重なっていたため、履歴を次行へ分離（`layout` 単体でも発生していた）。

配布承認: 新しい SHA-256 `b9754d1942065102959e425344bbf4742682b336a25257680d0d9a3db92897bd` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 4`。

未確認（実機で要確認）: iPhone/WKWebView でのボイス・BGM・効果音、セーフエリア、復帰、保存、オフライン起動、Xcode Archive/署名（Actions で確認）。ボイスはユーザー本人提供の録音という前提。

## 追記: No.011（ビンゴカード＆抽選ボールの3D化）— 2026-12-06

対象: `feat/puzdebi-bingo-3d`（基点 `main`／Build 4 `6dfd5ee`）。**TestFlightは発火していない**。
パズル盤面・HUD・ボタン・設定・ホームは2Dのまま、上部のビンゴカードと抽選ボールのみ Three.js r147（同梱・インライン）で立体化。
検証環境: Linux / Node.js 22.20.0 / Chromium（Playwright、ヘッドレス、SwiftShader）。Mac・Xcode・WebKit・iPhone実機は未使用。

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（5,126 assertions） |
| `node tests/test-app-vm.cjs` | PASS（No.009/No.010の回帰を含む） |
| `node tests/test-reload.cjs` | PASS |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `python3 tests/browser-3d.py`（HTTP＋file://、320/375/390/430 縦・844×390 横） | 152 checks PASS / 0 FAIL |
| `tools/release-gate.sh`（Release相当） | PASS（承認ハッシュ一致） |

ブラウザ試験の要点: console error 0・pageerror 0・failed request 0（HTTP/file://）、3D canvas が `#card`／`#ball` と±4pxで一致しパズル盤面と重ならない、DOMの25マス＋FREEが残る、3Dと2Dで描画が異なる、デモコピー（`window.TEST`、製品外）でチップ9＋FREE・リーチ点滅・ライン金色化・ボール落下、GAME OVER後に描画ループが停止、WebGL無効時に2Dカードへ自動フォールバック（エラー0）。

配布承認: 新しい SHA-256 `0ee8be825e9fafa98a15b426a16b4841248a7abe4a68befa88466e99b535f65f` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 4`（未発火）。

未確認（実機で要確認）: iPhone/WKWebViewでの3D表示（WebGL・file://・リサイズ追従）、GPU負荷・発熱・バッテリー、傾けたボード上の数字の可読性。カード引き継ぎ・全12LINE時のカード再配布はデモ操作で確認済みだが、長時間プレイでの挙動は実機で要確認。

## 追記: No.013（7点一括改修・3D拡大・ポップ字体・バイブ）— 2026-12-07

対象: `feat/puzdebi-bingo-3d`（基点 `main`／Build 4 `6dfd5ee`）。**TestFlightは発火していない**。
リモート2ブランチをマージ済み: `4d13c94`（No.011 パーフェクト祝福・200,000点・当たりカード演出）/ `e92f00f`（No.012 ライフ10・フラット得点）。
検証環境: Linux / Node.js 22.14.0 / Chromium（Playwright、ヘッドレス、SwiftShader）/ Swift 6.0.3（構文解析のみ）。Mac・Xcode・WebKit・iPhone実機は未使用。

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（9,468 assertions） |
| `node tests/test-app-vm.cjs` | PASS（No.009/No.010/No.012の回帰を含む） |
| `node tests/test-reload.cjs` | PASS（No.012ライフ10クランプ） |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `python3 tests/browser-3d.py`（HTTP＋file://、320/375/390/430 縦・844×390 横、デモ、バイブ、ソース整合） | 355 checks PASS / 0 FAIL |
| `python3 tools/build-bundle.py` | PASS（build-3d.pyの出力と一致・単一ファイル・外部参照0） |
| `swiftc -parse Puzdebi/PuzdebiApp.swift` | エラー0（構文のみ） |
| `tools/release-gate.sh`（Release相当） | PASS（承認ハッシュ一致） |

確認した内容: カードがAUTO BINGO行から始まり全サイズで拡大（390幅 191×187→216×210）しパズル盤面と重ならない、B/I/N/G/O球の文字インク0.168単位（従来0.078）・170px・白印刷面、パズル文字28.9px＋白フチ、左下メモが濃色バッジ（コントラスト7.7:1）、丸ゴシックのポップ書体、設定のバイブON/OFF（既定ON・保存・リロード保持）、タップ→`haptic` に `light`／ビンゴ→`success`／終了→`error`、ネイティブ無し時は `navigator.vibrate` に `[10]`・`[14,45,26]`、MANUAL時のSTARTボタンと非重複、WebGL無効時の2Dフォールバック、GAME OVER後の描画停止、console error 0・failed request 0。

配布承認: 新しい SHA-256 `2f7caecf65285cba144700183570d726d8380c94c6a3f3229bdb1bb1749488e2` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 4`（未発火）。

未確認（実機で要確認）: iPhone/WKWebViewでの3D表示、バイブの体感（Simulator不可）、GPU負荷・発熱、狭い左列（138px@390）の見え方、WebKitとChromiumの描画差。SwiftはiOS SDKでの型チェック・Archiveが未実施。

## 追記: No.014（消去ラインの光・終端の矢印→）— 2026-12-07

対象: `main` `b9be6ce`（Build 5）を基点。トモアキさんのBuild 5実機画面収録（`ScreenRecording_12-07-2026 01-29-37…mp4`）の指摘「パズルブロック消した時のアクションが無くなってます‼️ LINEで光らせて、どのLINEで消せたか分かりやすく、LINEの終わりの光は→みたいな終わり方」への対応。**TestFlight Build 6 を発火**。

### 原因（画面収録＋コード＋再現で特定）
- 消去演出そのものはBuild 5にも存在した（`effect()` のSVGトレイル／火花／タイルの`burst`）。
- 画面収録では消去時に**タイルのバーストも光の線も一切出ず、無反応のまま約0.3秒後に盤面が補充**されていた。Chromiumで `prefers-reduced-motion: reduce` を当てると同じ挙動を再現（`#fxlayer` が空・`.reduced .tile{animation:none!important}` でバースト停止・フレームの待ち時間だけ残る）。
- つまり**「演出を減らす」設定またはiOSの「視差効果を減らす」が有効な端末**では、消去演出が丸ごと無効化されていた。加えて通常時でも旧ラインはSVG 1.5〜3.2単位（実寸約5〜8px）の細いポリラインが0.24秒で12%まで減光するだけで、実機では「無い」と感じる強さだった。
- 対策として、光ラインを**軽減設定でも必ず描く**独立レイヤー（`#lineLayer`）に作り直した。

### 実装
- `tools/build-3d.py` に `pb14-clear`（CSS）と `clearLineFX()`（JS）を追加。`effect()` とは別レイヤーなので既存演出と競合しない。
- 消去したライン（横・縦・斜め／同時複数／連鎖）ごとに、太さ セル高さ×0.19（約9〜18px）の光の帯を先頭セルから走らせ、**終端は矢印（→）**。矢印はラインの向きに回転し、0.18秒遅れでポンと出る。各消去セルに火花、始点に発光。
- ロケットは左右（上下）2本、クロスは縦横4本の帯＋矢印、ボムは従来の衝撃波。
- 「演出を減らす」／Reduced Motion では `.calm`：アニメーションなしで**全長の帯＋矢印を静止表示**し、消去セルに白い縁取りを付ける（情報は落とさない）。
- 消去フレームの表示時間を 285ms→445ms（連鎖は最大640ms）に延ばし、ラインが補充で隠れる前に見えるようにした。タイルのバーストは0.24s→0.52sへ伸ばし、帯と同時に読めるようにした。

### 試験（Linux / Node.js 22.22.0 / Chromium headless）
| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（9,476 assertions） |
| `node tests/test-app-vm.cjs` | PASS |
| `node tests/test-reload.cjs` | PASS |
| `node tests/test-items.cjs` | 1960 cases PASS |
| `python3 tests/browser-3d.py` | **378 checks PASS / 0 FAIL**（No.014の23チェックを追加：横1本・斜め・2本同時・軽減モード・太さ/発光/矢印の実寸・セル中心を通る位置・補充後の片付け） |
| `python3 tools/build-bundle.py` | PASS（再現性・単一ファイル・外部参照0） |
| `tools/release-gate.sh` | PASS（承認ハッシュ一致） |

配布承認: 新SHA-256 `3c48975af2f784a881ffc3d8150aea49592b08cb3d4ec4ad1c36515521e198bc`。`CURRENT_PROJECT_VERSION = 6`。

スクショ: `downloads/puzdebi-3d-preview-v3/`（normal-1-grow / normal-2-arrow / calm-1-line / diagonal / combo-2lines）。

未確認: 実機iPhone/WKWebViewでの見え方（特に軽減モードでの静止ライン）、60fpsでのなめらかさ、GPU負荷。
