# No.012 — Life 10 / Flat bingo scoring

Base: `7e9d1ead632abe9c78a3de006c57dd00c7c53acf` (No.011 celebration branch).

- Normal initial/max life: 10. Practice remains unlimited. Existing save slots clamp life to 10; no retroactive score changes.
- Every newly completed card line: 10,000 points; all 12 lines: extra 30,000 once (150,000 total card scoring across runs). Existing line awards, recovery, audio, celebration durations (4300/5700 ms), card highlight, and carry rules unchanged.
- Japanese/English help and HUD updated; regression tests updated and deterministic award/reload cases added.
- Distribution approval hash deliberately not updated. TestFlight upload not requested. Node/browser/device execution remains pending; no test pass is asserted by this change.
