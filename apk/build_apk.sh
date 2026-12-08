#!/usr/bin/env bash
# 词流 · 把 ../词流-刷词单词本.html 打进一个只壳不联网的 APK。
# 依赖：Android SDK（build-tools + platform-34）、JDK 8+。
# 全部路径都能用环境变量覆盖，不需要改脚本。
set -euo pipefail
cd "$(dirname "$0")"

SDK="${ANDROID_SDK:-${ANDROID_HOME:-$HOME/Android/Sdk}}"
[ -d "$SDK" ] || { echo "找不到 Android SDK：$SDK（用 ANDROID_SDK 指定）" >&2; exit 1; }

BT="${BUILD_TOOLS:-$(ls -d "$SDK"/build-tools/* 2>/dev/null | sort -V | tail -1)}"
[ -x "$BT/aapt2" ] || { echo "找不到 build-tools（用 BUILD_TOOLS 指定）" >&2; exit 1; }

AJ="${ANDROID_JAR:-$SDK/platforms/android-34/android.jar}"
[ -f "$AJ" ] || { echo "找不到 android.jar：$AJ（用 ANDROID_JAR 指定）" >&2; exit 1; }

JAVAC="${JAVAC:-$(command -v javac || true)}"
[ -x "$JAVAC" ] || { echo "找不到 javac（装 JDK，或用 JAVAC 指定）" >&2; exit 1; }

VERSION_CODE="${VERSION_CODE:-102}"
VERSION_NAME="${VERSION_NAME:-6.11.20}"
KS="${KEYSTORE:-debug.keystore}"
OUT="${OUT_APK:-词流.apk}"
ROOT="$(pwd)/.."

echo "[1/8] 更新 assets/index.html"
mkdir -p assets
cp "$ROOT/词流-刷词单词本.html" assets/index.html

echo "[2/8] 清理旧构建"
rm -rf build/gen build/classes build/dex build/compiled.zip build/base.apk build/aligned.apk
mkdir -p build/gen build/classes build/dex

echo "[3/8] aapt2 compile"
"$BT/aapt2" compile --dir res -o build/compiled.zip

echo "[4/8] aapt2 link"
"$BT/aapt2" link -o build/base.apk -I "$AJ" \
  --manifest AndroidManifest.xml -A assets --java build/gen \
  --min-sdk-version 24 --target-sdk-version 34 \
  --version-code "$VERSION_CODE" --version-name "$VERSION_NAME" \
  build/compiled.zip

echo "[5/8] javac"
"$JAVAC" --release 8 -encoding UTF-8 -classpath "$AJ" \
  -d build/classes java/com/wordhse/flow/MainActivity.java build/gen/com/wordhse/flow/R.java

echo "[6/8] d8"
"$BT/d8" --lib "$AJ" --min-api 24 --output build/dex build/classes/com/wordhse/flow/*.class

echo "[7/8] 塞入 classes.dex"
(cd build && zip -q -j base.apk dex/classes.dex)
"$BT/zipalign" -p -f 4 build/base.apk build/aligned.apk

echo "[8/8] 签名"
if [ -f "$KS" ]; then
  "$BT/apksigner" sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
    --ks-key-alias androiddebugkey --min-sdk-version 24 \
    --out "$OUT" build/aligned.apk
  "$BT/apksigner" verify --print-certs "$OUT" | head -4
else
  # 没有 keystore 就交未签名包，装不上，但能验证打包流程
  cp build/aligned.apk "$OUT"
  echo "警告：没有 $KS，输出的是未签名 APK（Android 会拒装）" >&2
fi
echo "OK -> $(pwd)/$OUT  $(stat -c%s "$OUT") bytes"
