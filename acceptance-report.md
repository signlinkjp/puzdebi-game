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
