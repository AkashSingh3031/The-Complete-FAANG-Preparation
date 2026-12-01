# Weather Application (Android, Java)

An Android weather app: current conditions and a multi-day forecast for the device
location or a searched city.

## Building

This is a Gradle Android project. It cannot be compiled with plain `javac`, because the
sources import the Android SDK (`android.*`), AndroidX, Volley and Google Play Services,
which Gradle downloads.

| Requirement | Value (from `app/build.gradle`) |
|---|---|
| `compileSdk` / `targetSdk` | 33 |
| `minSdk` | 19 |
| Java source level | 1.8 |
| Main dependencies | AppCompat 1.6.1, Material 1.9.0, Volley 1.2.1, Play Services Location 21.0.1 |

```bash
./gradlew assembleDebug        # needs the Android SDK (ANDROID_HOME) and network access
./gradlew test                 # JVM unit tests in app/src/test
./gradlew connectedAndroidTest # instrumented tests in app/src/androidTest (needs a device/emulator)
```

Or open the folder in Android Studio and run the `app` configuration.

## Source layout

| Path | Contents |
|---|---|
| `app/src/main/java/com/aniketjain/weatherapp/` | `HomeActivity`, `SplashScreen` and the `adapter`, `location`, `network`, `toast`, `update`, `url` packages |
| `app/src/main/res/` | layouts, drawables and other resources |
| `app/src/test/`, `app/src/androidTest/` | unit and instrumented tests |
| `apk/` | prebuilt APK |

## Repository verification

`scripts/verify_all.py` skips `app/src/**/*.java` (11 files) with the reason recorded in
`scripts/verify_skips.json`: they need the Android SDK and Gradle and are not checked by
the repository's standalone compile gate. The folder name `androidTest` is kept exactly as
Gradle requires (see `scripts/platform_dir_exceptions.txt`).
