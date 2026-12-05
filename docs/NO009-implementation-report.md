# PUZZLE de BINGO!! No.009 — Home and settings
Date: 2026-12-06 JST
Base: 24e6398c3e90b160aa828b4609dca3df51d0e4f5 (main, No.008)
Development branch: feat/puzdebi-home-settings-no009
Implementation: e8fba2cf658024c403485f49b1b75d29bba68aee / fcea047de4e9bc7a81d88c62cca246edde013928
Test commit: 01e4b9cecbd6589825d16fd98caca51b6d0c35a0

## Implemented
- Fresh launch after an ended game shows the home menu; active saved games still resume by existing logic.
- Game Over retains Play Again and gains Home. Home preserves the completed score/card state and earned carry eligibility.
- In-game settings use the existing in-app quit confirmation, then end the game and return home; cancel stays in the game. Normal quit forfeits the current card; Practice retains its existing rule. No OS-level exit.
- Home settings: Japanese / English, BGM, effects, reduced motion, AUTO/MANUAL, help, privacy policy, About (0.3.0). Help/privacy/about return to settings. Language and ordinary preferences are shared between modes, saved under puzdebi-ui-preferences-v1. Game data stays mode-specific.
- In-app privacy policy is bundled offline. Public-page draft: docs/NO009-privacy-policy-draft.html. The support contact and public URL still require owner confirmation and publication. The privacy wording is based on the inspected offline HTML and Swift wrapper, not a full Apple SDK/telemetry audit.
- Approved play-panel markup, audio assets, Engine, Survival are byte-for-byte unchanged; no Build/Version change, no source approval hash update, no CI or Apple upload.

## Evidence
The latest connector-fetched sources and all four existing/extended test scripts were run using a JavaScript isolate with a minimal Node vm/fs/assert compatibility shim, not macOS/Xcode or a real DOM/browser.
- tests/test-final.cjs: PASS, 5,095 core/Survival assertions in this run (random card draw count varies).
- tests/test-items.cjs: PASS, 1,960 cases; scoring 1,114; simultaneous 728; chain 631.
- tests/test-app-vm.cjs: PASS original state transitions plus home/card preservation, shared preferences, language persistence, settings/info navigation and quit/cancel. The simulated DOM does not test actual visual layout or all translated text nodes.
- tests/test-reload.cjs: PASS.
- JS main script syntax compiled successfully.

## Release blockers
- Run the four Node scripts in the actual repo; verify in real browser and iPhone WKWebView: startup and active resume, safe areas, Game Over/Home/Play Again, normal/practice carry, settings access and cancel, language completeness and text fit in both languages, settings restore on restart, and offline policy.
- Verify actual App Store support contact; publish policy at a publicly accessible HTTPS URL and register URL in App Store Connect, and ensure the app's policy access satisfies guideline 5.1.1. Verify Apple privacy declarations with final build. No public URL has been published by this task.
- Do not reuse existing release approval SHA. After tests and owner approval, generate a new approved hash and choose next unused build number. No TestFlight upload or merge performed.
- Language scope is Japanese/English; further languages are not implemented. No extra service costs incurred.
