# No.010 実装レポート — 2026-12-06 JST

基点: `f711ee4`（No.009 / Build 3 の `main`）

## チャッピーの2ブランチ

| ブランチ | 先頭 | 内容 |
|---|---|---|
| `feat/puzdebi-no010-pop-voice-life12` | `a904c5f` | ポップなホーム、ビンゴボイス、抽選結果の残表示、ライフ12 |
| `feat/puzdebi-no010-voice-layout-life12` | `370a8ec` | ビンゴボイス、縦画面のBINGO欄を盤面の上へ、ライフ12 |

2本は親子ではなく、どちらも `f711ee4` から分岐した別実装（`370a8ec` は `a904c5f` の上位ではない）。内容を突き合わせると `pop` が `layout` の機能をほぼ含み、`layout` だけが持つのは縦画面の並び替えだったため、`pop` を土台に `layout` の差分を取り込んで統合した。

## 統合内容（`Puzdebi/www/index.html`）

1. ポップなホーム（放射グラデーション、BINGOボール、タイトル、NORMAL/PRACTICE/START!/設定）。
2. ビンゴ時にユーザー録音のボイス（`bingo_voice_clean(1).wav` 0.74秒 → mono MP3 24kHz、`SOUND_ASSETS.bingoVoice` に埋め込み）。デコード失敗時は従来の効果音へフォールバック。
3. 抽選結果の見える化: 次の抽選中も直前の球（例 `N-41`）を表示、`前回：N-41 ✓ 一致 / — なし`、一致マスに枠、履歴を `O-66 · N-41` 形式で表示。
4. 初期ライフ・上限12（HUD `12/12`、回復上限12）。遊び方の「最大15」を日英とも12へ修正（`pop` 側に残っていた記述ゆれ）。
5. 縦画面（〜570px）はBINGO欄を盤面の上、横画面は従来の左右2カラムを維持。

### 統合時に直したレイアウト

- 2カラムのサイド欄で「抽選履歴」と「引き継ぎメモ」が同じ行に重なり、履歴が長いと文字が衝突していた（`layout` 単体でも発生）。履歴を次の行へ送り、MANUAL時はSTART/STOPの下に2行並ぶよう調整。

## 検証（Linux / Node.js 22.22.0 / Chromium ヘッドレス）

| 試験 | 結果 |
|---|---|
| `node tests/test-final.cjs` | PASS（5,093 assertions） |
| `node tests/test-app-vm.cjs` | PASS（既存＋No.009＋No.010 ライフ上限・抽選結果表示） |
| `node tests/test-items.cjs` | `{"cases":1960,"scored":1114,"simultaneous":728,"chain":631,"result":"PASS"}` |
| `node tests/test-reload.cjs` | PASS |

実ブラウザ（390×844 / 320×568 / 844×390 / 430×932）:
- JSエラー0、失敗リクエスト0。ホームのカードと全ボタンが各画面内に収まる（320は縦スクロール、従来どおり）。
- 縦画面でBINGO欄が盤面の上、横画面で左右2カラム。
- 練習モードで実際に連鎖→抽選まで進め、`前回：N-41 ✓ 一致`・球の色（N）・一致マスの枠・`抽選：O-66 · N-41` を確認。MANUAL時にSTART/STOPと2行のメモが重ならないことも確認。
- 設定の開閉、JA→EN→JA の切替（`BINGOを作ろう！` / `Make BINGO!`）を確認。
- 埋め込みボイスは Chromium の `decodeAudioData` で 0.7399秒・44.1kHz・mono・peak 0.715 とデコード成功。

## 未確認（実機で要確認）

- iPhone / WKWebView での音（ボイス・BGM・効果音）、セーフエリア、復帰、保存、オフライン起動。
- Xcode の Archive / 署名 / アップロードは GitHub Actions の macOS ランナーで実行し、CIログとIPAで確認する。
- ボイスはユーザー本人が用意した録音という前提。第三者の音源でないことの最終確認はリリース判断側で行う。
- ライフ12は実機プレイで10/12/15と比べて決める想定だった値。Build 4 は12で配信する。
