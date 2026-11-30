#!/bin/bash
# Build the RubyOS Android Edition APK (manual aapt2/d8 pipeline — no Gradle).
# Works with any standard Android SDK install: set JAVA_HOME and ANDROID_HOME,
# or drop a toolchain next to this project (../toolchain/{jdk17,sdk}).
# Usage: ./build-apk.sh [path-to-android-edition.html]
set -euo pipefail

PROJ="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$PROJ")"
TC="$ROOT/toolchain"
export JAVA_HOME="${JAVA_HOME:-$TC/jdk17}"
export PATH="$JAVA_HOME/bin:$PATH"
SDK="${ANDROID_HOME:-$TC/sdk}"
BT="$SDK/build-tools/34.0.0"
ANDROID_JAR="$SDK/platforms/android-34/android.jar"
HTML_SRC="${1:-$ROOT/RubyOS-v5.9.34-AndroidEdition.html}"
BUILD="$PROJ/build"
KS="$ROOT/rubyos-release.jks"

[ -f "$HTML_SRC" ] || { echo "HTML source not found: $HTML_SRC"; exit 1; }
[ -f "$ANDROID_JAR" ] || { echo "android.jar not found under $SDK — set ANDROID_HOME."; exit 1; }

rm -rf "$BUILD"
mkdir -p "$BUILD/classes" "$BUILD/dex"

echo "== 1/6 bundle RubyOS HTML as assets/rubyos.html =="
cp "$HTML_SRC" "$PROJ/assets/rubyos.html"
md5sum "$PROJ/assets/rubyos.html"

echo "== 2/6 aapt2 compile resources =="
"$BT/aapt2" compile --dir "$PROJ/res" -o "$BUILD/compiled.zip"

echo "== 3/6 javac MainActivity =="
javac -encoding UTF-8 -source 8 -target 8 -bootclasspath "$ANDROID_JAR" \
      -d "$BUILD/classes" "$PROJ/src/com/rubyos/android/MainActivity.java"

echo "== 4/6 d8 dex =="
"$BT/d8" --release --lib "$ANDROID_JAR" --output "$BUILD/dex" \
      $(find "$BUILD/classes" -name '*.class')

echo "== 5/6 aapt2 link + zipalign =="
"$BT/aapt2" link -o "$BUILD/unsigned.apk" \
      -I "$ANDROID_JAR" \
      --manifest "$PROJ/AndroidManifest.xml" \
      -A "$PROJ/assets" \
      --min-sdk-version 26 --target-sdk-version 34 \
      --version-code 1 --version-name "5.9.34" \
      "$BUILD/compiled.zip"
(cd "$BUILD/dex" && zip -q "$BUILD/unsigned.apk" classes.dex)
"$BT/zipalign" -f 4 "$BUILD/unsigned.apk" "$BUILD/aligned.apk"

echo "== 6/6 sign (if a maintainer keystore is present) =="
if [ -f "$KS" ] && [ -f "$ROOT/keystore-note.txt" ]; then
  KS_PASS="$(grep '^Password' "$ROOT/keystore-note.txt" | sed 's/^Password *: *//')"
  OUT="$ROOT/RubyOS-Android.apk"
  "$BT/apksigner" sign --ks "$KS" --ks-key-alias rubyos \
        --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
        --out "$OUT" "$BUILD/aligned.apk"
  echo "== verify =="
  "$BT/apksigner" verify --print-certs "$OUT"
else
  OUT="$ROOT/RubyOS-Android-unsigned.apk"
  cp "$BUILD/aligned.apk" "$OUT"
  echo "No maintainer keystore found — wrote UNSIGNED apk (expected for F-Droid source builds)."
fi
"$BT/aapt2" dump badging "$OUT" | grep -E '^(package|application-label|sdkVersion|targetSdkVersion|uses-permission|application:)'
ls -la "$OUT"
echo "BUILD OK -> $OUT"
