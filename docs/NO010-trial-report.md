# No.010 trial — 2026-12-06 JST
Base f711ee4c66bba93d7a88c938b4bbd433ddbc0b25 (No.009 main, Build 3)
- Pop home only; existing game layout and Engine unchanged.
- User-supplied bingo_voice_clean(1).wav (0.74 s) converted to mono 24 kHz MP3, embedded in existing offline SOUND_ASSETS. Card BINGO plays voice plus existing tier effect at reduced gain; fallback if voice decode fails. No Woohoo audio supplied. Original license must be verified before release.
- Last completed ball and card hit/miss remain visible during next draw. Latest matched number outlined, history includes B/I/N/G/O prefix. No draw timing/scoring changes.
- Trial initial/max life 12; recovery amounts, uncapped time and practice mode unchanged. Existing saves clamped, historical scores retained; leaderboard fairness review before release.
- Verified inline JS syntax, Engine byte equality and 4576 direct engine/survival assertions in JS isolate. All four existing Node scripts also passed in a JS isolate using a minimal Node vm/fs/assert shim: 5,111 core assertions, 1,960 item cases, app state including new life cap and latest draw retention, and reload. Not a native Node/browser run. Embedded MP3 base64 length and FNV-1a verified against local conversion (3484 chars, 153085827); actual audio decoding/playback and iPhone WKWebView unverified.
- Release HOLD. No new approved SHA, no version/build change, no CI or Apple upload. Compare 10/12/15 by device playtesting before adopting. Old approval hash intentionally removed from trial branch.
