# RubyOS — Android Edition (wrapper)

A thin, dependency-free Android wrapper around **RubyOS**, a complete
single-file web operating system. The whole OS lives in one HTML file
(`assets/rubyos.html`, the phone-fit "Android Edition" build); this project
only gives it an installable Android home: one full-screen WebView activity,
no browser chrome, no third-party libraries, no analytics, no ads.

- Package: `com.rubyos.android`
- App label: **RubyOS**
- minSdk 26 (Android 8.0), targetSdk 34
- Permissions: `INTERNET`, `ACCESS_NETWORK_STATE` only (RubyOS's weather,
  maps and web features need the network; everything else is on-device)

## Layout

```
AndroidManifest.xml          the app manifest
src/com/rubyos/android/
  MainActivity.java          the single WebView activity (plain Java, no AndroidX)
res/                         launcher icons (ruby gem) + strings
assets/rubyos.html           the RubyOS Android Edition file (copied in at build time)
fastlane/                    store listing texts (used by F-Droid)
gen_icon.py                  regenerates the launcher icon set (needs Pillow)
build-apk.sh                 builds the APK (see below)
```

## Building

Needs a JDK 17 and the Android SDK (platform `android-34`, build-tools
`34.0.0`). No Gradle: `build-apk.sh` runs the SDK tools directly —
`aapt2 compile/link`, `javac`, `d8`, `zipalign`, `apksigner`.

```sh
export JAVA_HOME=/path/to/jdk17
export ANDROID_HOME=/path/to/android-sdk
./build-apk.sh /path/to/RubyOS-v5.9.34-AndroidEdition.html
```

- If a maintainer keystore (`../rubyos-release.jks` + `../keystore-note.txt`,
  deliberately **not** part of this repo) is present, the APK is signed with
  it and written to `../RubyOS-Android.apk` — that is the direct-download /
  sideload build.
- Without a keystore the script writes an **unsigned** APK and says so.
  That is the expected state for F-Droid: F-Droid builds this source with
  its own toolchain and signs the result with the F-Droid key, so updates
  to the F-Droid listing come through F-Droid. (An install signed by
  F-Droid and one signed by the maintainer key are different signers —
  Android treats them as different apps for updating purposes.)

## License

GNU General Public License v3.0 or later (GPL-3.0-or-later) — see the
`LICENSE` file in this repo. Chosen by the author; it also matches the
GPLv3 attribution rows RubyOS carries on its Version page for its
blueprint-level ports of Proton's GPLv3 apps.
