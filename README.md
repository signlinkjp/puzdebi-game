# PUZZLE de BINGO!! — TestFlight 準備パック
2026-12-05 / v0.3.0 FINAL RULES対象。

このリポジトリは、単一HTMLのゲームを WKWebView で包んだ iOS アプリと、GitHub Actions で TestFlight へ上げるためのワークフローをまとめたものです。ゲーム本体は `Puzdebi/www/index.html`（外部参照なし・完全オフライン）。

- Bundle ID: `jp.signlink.Puzdebi`（App Store Connect 登録済み・id `FJ6C6CGP3U`）
- 表示名: パズデビ / 版: 0.3.0
- TestFlight: `.github/workflows/ios-testflight.yml`（手動発火のみ）
- 配布ゲート: `tools/release-gate.sh` が `release-approved.sha256` と `Puzdebi/www/index.html` の一致を要求

## Actions でビルドする手順

1. Settings → Secrets and variables → Actions に7件を登録（下の「Secrets」）。
2. Actions →「iOS TestFlight」→ Run workflow（`signing=manual` / `upload=no`）で署名と IPA 生成だけを先に確認。
3. App Store Connect にアプリレコードを作成したら、`upload=yes` で再実行すると TestFlight に並ぶ。

### Secrets

| 名前 | 値 |
|---|---|
| `APP_STORE_CONNECT_KEY_ID` | App Store Connect の Team Key ID |
| `APP_STORE_CONNECT_ISSUER_ID` | 同じ画面の Issuer ID |
| `APP_STORE_CONNECT_PRIVATE_KEY` | `AuthKey_XXX.p8` の中身まるごと |
| `IOS_TEAM_ID` | `TGBNH8WJV6` |
| `IOS_DIST_CERT_P12_BASE64` | `base64 -w0 distribution-legacy.p12` |
| `IOS_DIST_CERT_PASSWORD` | その `.p12` のパスワード |
| `IOS_PROVISIONING_PROFILE_NAME` | `PUZZLE de BINGO App Store CI` |
| `IOS_PROVISIONING_PROFILE_BASE64` | （任意）プロファイル本体。未設定なら ASC キーで Xcode が取得 |

## 作業順序（元の指示書）
1. 最新v0.3.0チェックポイントを入手し、同梱のNo.006仕様・34項目の受入試験を完了。保護済みv0.2.3を上書きしない。
2. 承認レイアウトは `reference/approved-layout.css`（最初の調整版、追加カード拡大前）。元のHTMLとZIPもreferenceに隔離。v0.3.0で新設されたモード/引継ぎ/記録表示を潰さないこと。必要ならCSSを適用後に微調整し、元のレイアウトを再現。ルールやタイミングは変えない。
3. 単一HTML完成版を `python3 tools/stage-game.py /path/to/final/index.html --with-approved-layout` でDebug用に組み込む。CSS統合済みならフラグ不要。外部ファイル依存がある場合は手動でwww配下へコピーし相対参照・全資産の検証とハッシュ対象拡張が必要。このパックは従来の自己完結HTML前提。
4. MacのXcode 26以降・iOS 26以降SDKで `Puzdebi.xcodeproj` を開く。iOS deployment target 17.0・iPhone専用・WKWebViewローカル資産方式を暫定採用。DebugでSimulator/実機動作を確認。UIの上下安全領域、縦横、保存、離脱、音、画面ロック、復帰、無通信、全受入試験を確認する。WKWebViewのlocalStorage永続性・バックグラウンド挙動は未検証。必要ならネイティブ保存/ライフサイクル連携を追加して再テスト。
5. App Store Connectの実在する登録に合わせて `PRODUCT_BUNDLE_IDENTIFIER` とDevelopment Teamを設定。仮ID com.example.puzdebiは使用しない。Version 0.3.0・Build 1は暫定値、既存の登録/番号を照合して決定する。アイコンは既存アートを1024pxに変換。名称・略称の最終目視確認が必要。プライバシー、年齢制限、暗号化の質問は実装実態に沿って回答する。既存アプリや証明書は変更しない。
6. 全試験の結果と確認者・ビルド対象SHAを `acceptance-report.md` に記載。配布承認後、レビューしたHTMLの `shasum -a 256 Puzdebi/www/index.html | awk '{print $1}' > release-approved.sha256` を作成。ゲートは手動承認・SHA一致確認のみで、試験合格そのものを保証しない。
7. XcodeでProduct > Archive、OrganizerのDistribute AppからTestFlight内部テスト用としてアップロード。処理後にApp Store Connectで内部テスター割当。外部配布やApp Store公開は別途判断。追加費用やGitHub Actions利用量を確認してから実行する。

## 現時点（2026-12-06 未明・No.009 点検後）
- 本体v0.3.0は `Puzdebi/www/index.html` に統合済み。No.009適用後のSHA-256は `439c22036226c64e7cc8ebcfcdbaa5947ceaa93127e7aaf46033fe8c98f94f21`。ノードテスト4本 PASS、Chromium 実ブラウザで JS エラー0。
- Bundle ID を実IDへ変更済み、配布ゲート通過済み（`release-approved.sha256`）、`CURRENT_PROJECT_VERSION = 3`。
- 未確認: Mac/Xcode での Archive、WKWebView の永続保存・音・復帰、iPhone 実機。
- 参照旧作（v0.2.3）のZIPはこのリポジトリには含めず、`reference/old-source-sha256.txt` で同一性だけを残している。

Apple公式: https://developer.apple.com/jp/support/upcoming-requirements/requirement-20260428a/ ; https://developer.apple.com/jp/help/app-store-connect/manage-builds/upload-builds ; https://developer.apple.com/jp/help/app-store-connect/test-a-beta-version/add-internal-testers/

## No.007 進捗
`Puzdebi/www/index.html` にv0.3.0と採用CSSを統合済み。点検結果は `acceptance-report.md`（末尾の「追記」）。配布ゲートは `release-approved.sha256` により通過する。Apple 送信はまだ（アプリレコード作成後に Actions から）。

## No.008 進捗（2026-12-06）
- 参考実装ZIPの差分3点だけを現行v0.3.0へ統合（参考HTMLは製品に入れていない）。
  1. 設定からの終了をネイティブ `confirm()` からダイアログ内の「終了する／キャンセル」へ
  2. アイテム発動の範囲内にある他アイテムも通常ブロックと同じく消える（追加発動なし・範囲外は残る）
  3. アイテム起点のBINGOで各成立の獲得点と合計トーストを表示（得点加算は従来どおり1回）
- 新SHA-256 `2795553a71a5e9ba6889ed9520909b942d24fbf9de040777e2a52e1c77da81f6` で `release-approved.sha256` を更新。CURRENT_PROJECT_VERSION = 2。
- 試験: `node tests/test-final.cjs` / `test-app-vm.cjs` / `test-reload.cjs` / `test-items.cjs`（No.008用1960ケース）すべてPASS、Chromium実ブラウザでJSエラー0。詳細は `acceptance-report.md` の No.008 追記。
- TestFlight は `.github/workflows/ios-testflight.yml` を `signing=manual` / `upload=yes` / `build_number=2` で1回発火する。

## No.009 進捗（2026-12-06）
- ホーム画面（`PUZZLE de BINGO!!` / NORMAL・PRACTICE / START! / 設定）、GAME OVER の「もう一度プレイ」＋「ホームへ」、共有設定（言語 JA/EN・演出・BGM・効果音・AUTO/MANUAL）、遊び方・プライバシーポリシー・アプリ情報（Version 0.3.0）を統合。言語と通常設定は `puzdebi-ui-preferences-v1` でモード共通、ゲームデータはモード別のまま。
- 新SHA-256 `439c22036226c64e7cc8ebcfcdbaa5947ceaa93127e7aaf46033fe8c98f94f21` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 3`。
- 試験: `node tests/test-final.cjs` / `test-app-vm.cjs` / `test-reload.cjs` / `test-items.cjs` すべてPASS、Chromium（390×844）で43チェックPASS・JSエラー0、No.008回帰（アイテム爆風・得点トースト）PASS。詳細は `acceptance-report.md` の No.009 追記。
- 点検時の微修正2点: 設定の抽選モード `select` の文字切れ（`AUTO`→`AUT`）を修正、英語起動時の初期案内 `BINGOを作ろう！` を翻訳。
- TestFlight は `.github/workflows/ios-testflight.yml` を `signing=manual` / `upload=yes` / `build_number=3` で1回発火する。
- 未対応: 公開用プライバシーポリシーURLとサポート窓口（`docs/NO009-privacy-policy-draft.html` はドラフト）。App Store 提出前に必要。

## No.010 進捗（2026-12-06）
- ポップなホーム（放射グラデーション＋BINGOボール）、ビンゴ時のユーザー録音ボイス、直前の抽選結果の残表示（`前回：N-41 ✓ 一致`・球の色・一致マスの枠・`O-66 · N-41` 形式の履歴）、初期/上限ライフ12を統合。
- 縦画面（〜570px）はBINGO欄を盤面の上、横画面は従来の左右2カラム。チャッピーの2ブランチ（`a904c5f` / `370a8ec`）は親子ではなく別分岐だったため、両方の機能を和集合にした。
- 新SHA-256 `b9754d1942065102959e425344bbf4742682b336a25257680d0d9a3db92897bd` で `release-approved.sha256` を更新。`CURRENT_PROJECT_VERSION = 4`。
- 試験: Node 4本すべてPASS（`test-final` 5,093 assertions）、Chromium 4サイズでJSエラー0、練習モードの実抽選まで確認。詳細は `docs/NO010-implementation-report.md` と `acceptance-report.md` の No.010 追記。
- TestFlight は `.github/workflows/ios-testflight.yml` を `signing=manual` / `upload=yes` / `build_number=4` で1回発火する。
- 未対応: 実機でのボイス再生確認。公開用プライバシーポリシーURLとサポート窓口（`docs/NO009-privacy-policy-draft.html` はドラフト）は App Store 提出前に必要。

## No.011 進捗（2026-12-06・3Dビンゴ演出 / TestFlightなし）
- ブランチ `feat/puzdebi-bingo-3d`（`main` の Build 4・`6dfd5ee` から分岐）。**TestFlightは発火していない**（`CURRENT_PROJECT_VERSION = 4` のまま）。
- パズル盤面・HUD・設定・ホームは2Dのまま。プレイ画面上部のビンゴカードと抽選ボールだけを Three.js（r147 UMD を `tools/three147.min.js` からHTMLへインライン埋め込み、CDNなし・外部通信ゼロ）で立体化した。立体的なボード／BINGO球／列色チップのポップ／リーチの点滅／ビンゴラインの発光／抽選ボールの落下・回転を実装。`file://` で動作。
- ゲーム本体への変更は `renderSide()` 末尾の同期フック1行のみ。WebGLが使えない端末では何も初期化せず、従来の2Dカード・ボールをそのまま表示する。
- 新SHA-256 `0ee8be825e9fafa98a15b426a16b4841248a7abe4a68befa88466e99b535f65f` で `release-approved.sha256` を更新（配布ゲートPASS）。
- 試験: Node 4本すべてPASS（`test-final` 5,126 assertions）、`tests/browser-3d.py` が HTTP と `file://` × 5サイズで **152チェックPASS**（console error 0、パズルと非重複、WebGLなしフォールバック、GAME OVER後の描画停止を含む）。
- 詳細: `docs/NO011-3d-bingo-report.md`。スクショ: `downloads/puzdebi-3d-preview/`。実機iPhone/WKWebViewでの見え方・GPU負荷は未確認。

## No.013 進捗（2026-12-07・3D拡大・ポップ字体・バイブ / TestFlightなし）
- ブランチ `feat/puzdebi-bingo-3d` に、リモートの2ブランチを実マージ済み（`4d13c94` No.011 パーフェクト祝福→追加200,000点・当たりカード演出・演出5700/4300ms / `e92f00f` No.012 ライフ10・1LINE=10,000点固定＋全12LINEで30,000点）。`main`（Build 4）は未変更、**TestFlightは発火していない**。
- 7点の改修: ① B/I/N/G/O球の文字を球半径0.16・白印刷面・170px文字（実寸2.15倍） ② 3DカードをAUTO BINGOと同じ行から開始し216×210へ拡大（390幅・+27%面積） ③ 左下メモを濃色バッジ化（コントラスト1.19:1→7.7:1） ④ オフラインのまま丸ゴシックのポップ書体へ統一 ⑤ パズル文字を23.4→28.9pxへ拡大＋白フチ ⑥ `WKScriptMessageHandler(haptic)`＋`UIImpactFeedbackGenerator` と `navigator.vibrate` フォールバック、設定にバイブON/OFF（保存対象） ⑦ No.012仕様のテスト取り込み。
- `tools/build-3d.py` は冪等化（何度実行しても同一SHA）。`tools/build-bundle.py` を新設し、再現性・単一ファイル・外部参照0を監査。
- 新SHA-256 `2f7caecf65285cba144700183570d726d8380c94c6a3f3229bdb1bb1749488e2` で `release-approved.sha256` を更新（配布ゲートPASS）。`CURRENT_PROJECT_VERSION = 4`。
- 試験: Node 4本PASS、`tests/browser-3d.py` **355 checks PASS**（HTTP/file://×5サイズ＋デモ＋バイブ＋Swift/Web整合）、`tools/build-bundle.py` PASS、`swiftc -parse` エラー0。
- 詳細: `docs/NO013-ui-haptics-report.md`。スクショ: `downloads/puzdebi-3d-preview-v2/`。実機iPhone/WKWebViewのバイブ・3D表示・GPU負荷は未確認。

## No.014 進捗（2026-12-07・消去ラインの光＋終端矢印 / TestFlight Build 6）
- Build 5 の実機画面収録で「消した時のアクションが無い」との指摘。原因は、消去演出が **「演出を減らす」またはiOSの「視差効果を減らす」で丸ごと無効化**されていたこと（Chromiumの `prefers-reduced-motion: reduce` で同一挙動を再現）。通常時も旧ラインは細いSVGポリラインで見落としやすかった。
- `tools/build-3d.py` の `pb14-clear` / `clearLineFX()` で、**横・縦・斜め・同時複数・連鎖・ロケット/クロス**の消去ラインに太い光の帯を走らせ、**終端を矢印（→）**に。軽減設定でも静止した帯＋矢印を必ず表示する。
- 消去フレームを285→445ms（連鎖は最大640ms）、タイルのバーストを0.24→0.52sへ延長。
- 新SHA-256 `3c48975af2f784a881ffc3d8150aea49592b08cb3d4ec4ad1c36515521e198bc`、`CURRENT_PROJECT_VERSION = 6`。
- 試験: Node 4本 PASS、`tests/browser-3d.py` **378 checks PASS**、`tools/build-bundle.py` PASS、リリースゲート PASS。
- スクショ: `downloads/puzdebi-3d-preview-v3/`。TestFlight は `signing=manual` / `upload=yes` / `build_number=6`。
