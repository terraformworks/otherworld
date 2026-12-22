#!/bin/sh
# Builds Otherworld and puts it on the Android phone plugged into this Mac.
cd "$(dirname "$0")" || exit 1
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}" JAVA_HOME="${JAVA_HOME:-$(/usr/libexec/java_home -v 17)}"
adb="$ANDROID_HOME/platform-tools/adb"
phone=$("$adb" devices | awk 'NR>1 && $2=="device" && $1 !~ /^emulator/ {print $1; exit}')
if [ -z "$phone" ]; then
  if "$adb" devices | grep -q unauthorized; then echo "Your phone is asking whether to trust this Mac. Tap Allow, then run this again."
  else echo "No phone found. Turn on USB debugging, plug it in with a cable that carries data, and run this again."; fi
  exit 1
fi
./gradlew -q assembleDebug && "$adb" -s "$phone" install -r app/build/outputs/apk/debug/app-debug.apk && "$adb" -s "$phone" shell am start -n com.terraformworks.otherworld/.MainActivity >/dev/null && echo "Otherworld is open on your phone."
