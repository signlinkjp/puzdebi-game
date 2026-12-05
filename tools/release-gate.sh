#!/bin/sh
set -eu
cd "${SRCROOT:-$(dirname "$0")/..}"
[ "${CONFIGURATION:-Release}" = Debug ] && [ "${ACTION:-build}" != install ] && exit 0
fail(){ echo "error: HOLD: $*" >&2; exit 1; }
[ -s release-approved.sha256 ] || fail 'No reviewed candidate approval hash.'
[ -s acceptance-report.md ] || fail 'No acceptance report.'
[ "${PRODUCT_BUNDLE_IDENTIFIER:-com.example.puzdebi}" != com.example.puzdebi ] || fail 'Set real App Store Connect bundle identifier.'
[ -n "${DEVELOPMENT_TEAM:-}" ] || fail 'Set Apple Developer Team.'
actual=$(shasum -a 256 Puzdebi/www/index.html | awk '{print $1}')
expected=$(cat release-approved.sha256)
[ "$actual" = "$expected" ] || fail 'Candidate changed since approval.'
! grep -Fxq "$actual" reference/old-source-sha256.txt || fail 'Legacy v0.2.3 not allowed.'
grep -q '0.3.0' Puzdebi/www/index.html || fail 'Expected v0.3.0.'
echo 'Manual approval hash matches. This is not independent test certification.'
