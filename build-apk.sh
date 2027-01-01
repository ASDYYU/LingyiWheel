#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Build and sign the Android APK for 灵异复苏·转盘人生.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$ROOT/source"
AAPT2="${AAPT2:-aapt2}"
ZIPALIGN="${ZIPALIGN:-zipalign}"
APKSIGNER="${APKSIGNER:-apksigner}"
ANDROID_JAR="${ANDROID_JAR:-/usr/lib/android-sdk/platforms/android-23/android.jar}"
D8_JAR="${D8_JAR:-}"
KEYSTORE="${KEYSTORE:-$ROOT/signing/lingyi-release.jks}"
KEY_ALIAS="${KEY_ALIAS:-lingyi}"
KEY_PASS="${KEY_PASS:-${KS_PASS:-}}"
OUT_DIR="${OUT_DIR:-$ROOT/dist}"
VERSION_NAME="${VERSION_NAME:-0.12}"
VERSION_CODE="${VERSION_CODE:-12}"

for tool in "$AAPT2" "$ZIPALIGN" "$APKSIGNER" javac java zip; do
  command -v "$tool" >/dev/null 2>&1 || { echo "缺少工具: $tool" >&2; exit 1; }
done
[ -f "$ANDROID_JAR" ] || { echo "找不到 android.jar: $ANDROID_JAR" >&2; exit 1; }
[ -n "$D8_JAR" ] && [ -f "$D8_JAR" ] || { echo "请设置 D8_JAR 指向 r8/D8 jar" >&2; exit 1; }
[ -f "$KEYSTORE" ] || { echo "找不到 keystore: $KEYSTORE" >&2; exit 1; }
[ -n "${KS_PASS:-}" ] || { echo "请设置 KS_PASS（keystore 密码，也可用 KEY_PASS）" >&2; exit 1; }

# Rebuild the web page and keep the APK assets in sync.
(cd "$SRC" && python3 build.py)
cp "$SRC/apk-index.html" "$SRC/apk/assets/index.html"
cp "$SRC/game.js" "$SRC/apk/assets/game.js"
cp "$SRC/icon.png" "$SRC/apk/assets/icon.png"
[ -f "$SRC/bgm.m4a" ] && cp "$SRC/bgm.m4a" "$SRC/apk/assets/bgm.m4a"
cp "$ROOT/LICENSE" "$SRC/apk/assets/LICENSE"
cp "$ROOT/THIRD-PARTY-NOTICES.md" "$SRC/apk/assets/THIRD-PARTY-NOTICES.md"

BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$BUILD/gen" "$BUILD/classes" "$BUILD/dex" "$OUT_DIR"

"$AAPT2" compile --dir "$SRC/apk/res" -o "$BUILD/res.zip"
"$AAPT2" link -o "$BUILD/base.apk" \
  -I "$ANDROID_JAR" \
  --manifest "$SRC/apk/AndroidManifest.xml" \
  -A "$SRC/apk/assets" \
  --java "$BUILD/gen" \
  --min-sdk-version 23 \
  --target-sdk-version 29 \
  --version-code "$VERSION_CODE" \
  --version-name "$VERSION_NAME" \
  --auto-add-overlay \
  "$BUILD/res.zip"

mapfile -t JAVA_FILES < <(find "$SRC/apk/src" "$BUILD/gen" -name '*.java')
javac -source 8 -target 8 -Xlint:-options -encoding UTF-8 \
  -classpath "$ANDROID_JAR" -d "$BUILD/classes" "${JAVA_FILES[@]}"

mapfile -t CLASS_FILES < <(find "$BUILD/classes" -name '*.class')
java -cp "$D8_JAR" com.android.tools.r8.D8 --release \
  --lib "$ANDROID_JAR" --min-api 23 \
  --output "$BUILD/dex" "${CLASS_FILES[@]}"

cp "$BUILD/base.apk" "$BUILD/unsigned.apk"
(cd "$BUILD/dex" && zip -q "$BUILD/unsigned.apk" classes.dex)
"$ZIPALIGN" -f 4 "$BUILD/unsigned.apk" "$BUILD/aligned.apk"

APK="$OUT_DIR/灵异复苏·转盘人生-v${VERSION_NAME}.apk"
KS_PASS="$KS_PASS" KEY_PASS="$KEY_PASS" "$APKSIGNER" sign \
  --ks "$KEYSTORE" --ks-key-alias "$KEY_ALIAS" \
  --ks-pass env:KS_PASS --key-pass env:KEY_PASS \
  --out "$APK" "$BUILD/aligned.apk"
rm -f "$APK.idsig"

"$APKSIGNER" verify --verbose "$APK"
"$ZIPALIGN" -c 4 "$APK"
echo "APK: $APK"
