# Tesseract4Android spec

Scope: the haziaferi fork of Tesseract4Android, an Android library (AAR) wrapping Tesseract OCR and Leptonica, as built, tested and released from this repository.

History: `SPEC-history.md`, one line per change. It is never a source of current rules.

Kinds: O owner rule · D decided · I inherited · A assumed · Q open.

## Rule index

| ID | Name | Section |
|---|---|---|
| D-R01 | Users | 1. Purpose and jobs |
| D-R02 | Jobs and how often | 1. Purpose and jobs |
| D-R03 | Relationship to upstream | 1. Purpose and jobs |
| O-R04 | API compatibility | 2. Public API |
| O-R05 | Package names | 2. Public API |
| D-R06 | Threads and stopping | 2. Public API |
| D-R07 | Orientation detection | 2. Public API |
| D-R08 | Recognition defaults | 2. Public API |
| D-R09 | Preprocessing recipe | 2. Public API |
| D-R10 | PDF output | 2. Public API |
| D-R11 | Variants | 3. Build |
| D-R12 | Native code in debug builds | 3. Build |
| D-R13 | Android versions | 3. Build |
| D-R14 | ABIs | 3. Build |
| D-R15 | NDK and page size | 3. Build |
| D-R16 | Java level and dependencies | 3. Build |
| D-R17 | Build JDK | 3. Build |
| D-R18 | Sample app | 3. Build |
| D-R19 | Bundled library sources | 4. Bundled libraries |
| O-R20 | Updating a bundled library | 4. Bundled libraries |
| O-R21 | JPEG codec | 4. Bundled libraries |
| D-R22 | Security advisories | 4. Bundled libraries |
| D-R23 | Following upstream | 4. Bundled libraries |
| D-R24 | Traineddata | 5. Language data |
| D-R25 | Test plan | 6. Testing and CI |
| D-R26 | CI workflow security | 6. Testing and CI |
| O-R27 | Release gate | 7. Releases |
| O-R28 | Versions and tags | 7. Releases |
| O-R29 | How changes land | 7. Releases |
| D-R30 | The jpeg-eval branch | 8. Research |
| D-R31 | Kotlin API | Out of scope |
| D-R32 | Online or LLM OCR | Out of scope |
| D-R33 | Maven Central | Out of scope |
| D-R34 | eyes-two | Out of scope |
| D-R35 | Platforms other than Android | Out of scope |

## Glossary

| Term | Meaning |
|---|---|
| Consumer app | An Android app that depends on a released version of this library through JitPack. |
| Variant | One of the two published builds of the library: Standard (single-threaded) or OpenMP (multi-threaded). |
| Bundled libraries | The four C and C++ libraries whose source is copied into `tesseract4android/src/main/cpp` and compiled into the AAR. |
| Golden baseline | The expected decoder, encoder and OCR output stored in `tesseract4android/src/androidTest/assets/golden/expected-<abi>.tsv`. |
| OSD | Tesseract's orientation and script detection, run through `detectOrientationScript()` with the `osd` language. |
| Traineddata | A Tesseract language model file (`*.traineddata`) in a `tessdata` directory. |
| Stacked preprocessing | Darkest channel (min of R, G, B), then background normalization, then a 2x upscale capped at 20 megapixels, applied to a page before OCR. |
| Release gate | The checks in R27 that must hold before a version is tagged. |

## 1. Purpose and jobs

Tesseract4Android lets an Android app read text from images on the device, with no network. The fork exists because ScanKnifePlus needs a Tesseract build that keeps up with current Tesseract, Leptonica, NDK and Android Gradle Plugin releases, and that can stop a recognition cleanly; it was picked over the other Tesseract-on-Android projects by the ranking in `tools/jpegbench/score_ocr.py` on the `jpeg-eval` branch.

### D-R01 · Users

**Rule:** The library is built for ScanKnifePlus first. Any other consumer app may use a released version through JitPack, but no support or schedule is promised to it.

**Values:**

| User | What they get |
|---|---|
| ScanKnifePlus | every rule in this spec, and the OpenMP variant tested on its devices |
| Other consumer apps | the published artifacts and the README, as they are |
| The owner | the build, the tests and the release steps in this spec |

**Evidence:** ScanKnifePlus depends on `com.github.haziaferi.Tesseract4Android:tesseract4android-openmp:4.12.0` (`ScanKnifePlus/gradle/libs.versions.toml:23` and `:49`); checked 2026-12-10.

**Acceptance:** none: this names the audience; R04 and R27 carry the checks that protect it.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R02 · Jobs and how often

**Rule:** The library serves the jobs below, as often as each row says.

**Values:**

| Job | Who | How often | Done when |
|---|---|---|---|
| As an app developer, I read the text of a page image so my app can search or copy it | consumer app | every scan | `getUTF8Text()` or the result iterator returns the page's words |
| As an app developer, I turn a page the right way up before reading it | consumer app | every page | `detectOrientationScript()` returns the rotation, or null for too little text |
| As an app user, I cancel a long recognition | consumer app | whenever a user cancels | `recognize()` returns false soon after `stop()` |
| As the owner, I update a bundled library | owner | a few times a year | the golden baseline passes or its changes are reviewed (R20) |
| As the owner, I release a version | owner | once per feature | the tag passes the release gate (R27) |

**Acceptance:** none: this ranks jobs; the rules that serve them carry their own checks.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R03 · Relationship to upstream

**Rule:** This repository is an independent, maintained fork of `adaptech-cz/Tesseract4Android`. Upstream changes are taken when they are useful, and fixes made here are not sent upstream.

**Values:**

| Remote | Repository | Role |
|---|---|---|
| `origin` | `haziaferi/Tesseract4Android` | where every change lands |
| `upstream` | `adaptech-cz/Tesseract4Android` | read only, a source of changes |

**Acceptance:** none: a working practice; R23 says when upstream is looked at.

**Not:** Sending fixes upstream as pull requests, such as the heap overflow fix in `getSymbolChoicesAndConfidence` (`18777ef`): not part of this fork's work.

**Since:** 2026-12-10 · owner · agreed rewording

## 2. Public API

### O-R04 · API compatibility

**Rule:** The public Java API stays source-compatible within a major version. Removing a public method, or changing its signature or meaning, needs the next major version (5.0).

**Why:** ScanKnifePlus and other consumer apps bump minor and patch versions by PR without code changes, so those bumps must never break a build.

**Acceptance:** Between two tags of one major version, no public class, method or constant in `com.googlecode.tesseract.android` or `com.googlecode.leptonica.android` is removed or changes signature, as a diff of the two tags' public declarations shows.

**Since:** 2026-12-10 · owner · agreed rewording

### O-R05 · Package names

**Rule:** The Java packages stay `com.googlecode.tesseract.android` and `com.googlecode.leptonica.android`, and the Android namespace stays `cz.adaptech.tesseract4android`.

**Why:** Code written for tess-two or for upstream Tesseract4Android then works with this fork unchanged.

**Evidence:** `tesseract4android/build.gradle:7` sets the namespace; the sources live under `tesseract4android/src/main/java/com/googlecode`; checked 2026-12-10.

**Acceptance:** The AAR's `classes.jar` holds the public classes under `com/googlecode/tesseract/android` and `com/googlecode/leptonica/android`, and its manifest's package is `cz.adaptech.tesseract4android`.

**Not:** Renaming to a `haziaferi` package: a break of R04 that buys nothing.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R06 · Threads and stopping

**Rule:** A `TessBaseAPI` instance is used from one thread at a time; parallel work takes one instance per thread. `stop()` may be called from any thread and behaves as the rows below say.

**Values:**

| Case | Behaviour |
|---|---|
| `stop()` while `recognize()` runs | `recognize()` returns false; the words read before the stop remain readable |
| `stop()` before `recognize()` starts | the stop holds until the next `setImage()` or `clear()`; `recognize()` then returns false without reading |
| `stop()` while `getHOCRText()` runs | `getHOCRText()` is cancelled |
| `stop()` before `getHOCRText()` starts | no effect on it |
| `getUTF8Text()` with no `recognize()` before it | cannot be stopped |
| `stop()` after `recycle()` | throws `IllegalStateException` |

**Evidence:** `TessBaseAPI.java:1052` (`recognize()`) and `:1151`-`1162` (`stop()` and its contract); added in `2a514ae`; checked 2026-12-10. `testStop` covers a stop while `getHOCRText()` runs. Not checked by any test: the rows for a stop before `getHOCRText()`, `getUTF8Text()` alone, and a stop after `recycle()`.

**Acceptance:** Every row has a test in `TessBaseAPITest`, and they pass on the OnePlus 6T, among them `testStop`, `testRecognize`, `testRecognize_stopBeforeStart`, `testRecognize_stop` and `testStop_fromAnotherThreadWhileProgressIsReported`.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R07 · Orientation detection

**Rule:** `detectOrientationScript()` returns the clockwise rotation that puts the page upright, with its confidence, or null when the page has too little text. It runs on its own instance initialized with the `osd` language and `OEM_TESSERACT_ONLY`.

**Evidence:** `TessBaseAPI.java:918`; added in `567bcaa`; checked 2026-12-10.

**Acceptance:** `TessBaseAPITest` passes `testDetectOrientationScript` and `testDetectOrientationScriptAfterRecycle`.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R08 · Recognition defaults

**Rule:** The library keeps Tesseract's own defaults for resolution, page segmentation and confidence. The settings in the README's "Reading pages well" section are advice for consumer apps, not library defaults.

**Why:** Changing a default changes the output of every existing consumer app, which R04 protects.

**Values:**

| Setting | Library default | README advice |
|---|---|---|
| `user_defined_dpi` | unset | `200`, after scaling the page to 200 DPI |
| Page segmentation | `PSM_SINGLE_BLOCK` | `PSM_AUTO` for ordinary and multi-column pages, `PSM_SINGLE_BLOCK` for tables, `PSM_SINGLE_COLUMN` for receipts |
| Turning by OSD | never automatic | only at an orientation confidence of 3 or more |
| Word confidence filter | none | drop words below 40 |

**Evidence:** Tesseract's API defaults `tessedit_pageseg_mode` to `PSM_SINGLE_BLOCK` (`tesseract/src/src/ccmain/tesseractclass.cpp:77` under `tesseract4android/src/main/cpp`), and the wrapper changes variables and the page segmentation mode only in `setVariable()` and `setPageSegMode()`; checked 2026-12-10. The advice comes from about 80 pages read on the OnePlus 6T (README, "Reading pages well"); ScanKnifePlus applies it in its own spec's OCR settings rule.

**Acceptance:** `TessBaseAPI` sets no Tesseract variable and no page segmentation mode that the caller did not ask for.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R09 · Preprocessing recipe

**Rule:** Stacked preprocessing is offered as a documented recipe in the README, built from the existing Leptonica wrappers, with no new library method.

**Why:** On the October 2026 benchmark the recipe (option D) and an opt-in method (option B) tied on every measured criterion; the recipe adds no API to keep compatible under R04.

**Evidence:** `tools/jpegbench/RESULTS.md` on `jpeg-eval` (`ae9639c`), section "Adding the stacked pipeline": CER 0.544% to 0.284% on 419 synthetic JPEGs; book pages 99.51% to 99.60% words found with the 20 MP cap. Not checked: the README has no such section yet.

**Acceptance:** The README has a section giving the three steps, the 20 MP cap, and how to map word boxes back to the original image, and its code compiles against the released API.

**Not:** Turning the pipeline on by default (option C): it ranked below doing nothing and changes every consumer app's output.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R10 · PDF output

**Rule:** `TessPdfRenderer` stays in the public API and is tested, though ScanKnifePlus does not use it.

**Evidence:** `TessPdfRenderer.java` and `TessPdfRendererTest.java`; ScanKnifePlus's spec rules out using it for its text layer; checked 2026-12-10.

**Acceptance:** `TessPdfRendererTest` passes on the OnePlus 6T.

**Since:** 2026-12-10 · owner · agreed rewording

## 3. Build

### D-R11 · Variants

**Rule:** Both variants are published at every version, and the README describes both without recommending one.

**Values:**

| Variant | Flavor | Artifact | Threads |
|---|---|---|---|
| Standard | `standard` | `tesseract4android` | one |
| OpenMP | `openmp` | `tesseract4android-openmp` | many, OpenMP linked statically |

**Evidence:** `tesseract4android/build.gradle` `productFlavors` and `publishing`; checked 2026-12-10.

**Acceptance:** JitPack lists both artifacts for every tag.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R12 · Native code in debug builds

**Rule:** The debug build type compiles the native code with `CMAKE_BUILD_TYPE=Release`.

**Why:** Debug-built Tesseract is too slow to use in a consumer app's debug build.

**Evidence:** `tesseract4android/build.gradle:50`; checked 2026-12-10.

**Acceptance:** The CMake arguments of the debug variant include `-DCMAKE_BUILD_TYPE=Release`.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R13 · Android versions

**Rule:** The library supports Android 5.0 (API 21) and later. While minSdk is below 26, the library's own Java code uses no Java 8+ library API that needs desugaring.

**Why:** A library cannot turn on desugaring for its consumer apps, so such an API would crash on API 21 to 25 (android-app-auditor BUILD-012).

**Values:**

| Setting | Value |
|---|---|
| `minSdk` | 21 |
| `compileSdk` | 37 |
| test and lint `targetSdk` | 37 |

**Evidence:** `tesseract4android/build.gradle:12`; no `java.time`, `java.util.stream` or `java.util.function` in `tesseract4android/src/main/java`; checked 2026-12-10.

**Acceptance:** `minSdk` is 21, and a search of `tesseract4android/src/main/java` finds no `java.time`, `java.util.stream` or `java.util.function`.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R14 · ABIs

**Rule:** The AAR holds native libraries for all four ABIs: `armeabi-v7a`, `arm64-v8a`, `x86` and `x86_64`.

**Why:** Consumer apps run on emulators as well as phones.

**Evidence:** `abiFilters` is left unset in `tesseract4android/build.gradle`, so every ABI is built; checked 2026-12-10.

**Acceptance:** The released AAR has a `jni/<abi>/` folder for each of the four ABIs.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R15 · NDK and page size

**Rule:** Native code is built with NDK r27d (`27.3.13750724`) and `ANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON`, so it loads on devices with 16 KB memory pages.

**Evidence:** `tesseract4android/build.gradle:9` and `:23`; checked 2026-12-10. Not checked: the alignment of the built `.so` files.

**Acceptance:** Every `.so` in the released AAR has all its `LOAD` segments aligned to 16 KB (`0x4000`) or more.

**Not:** Moving to NDK r28 or later with no other reason: r27d with the flag gives the same alignment.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R16 · Java level and dependencies

**Rule:** The library compiles to Java 17 bytecode, and its only runtime dependency is `androidx.annotation:annotation:1.3.0`.

**Why:** Annotation 1.3.0 is the last version that pulls in no `kotlin-stdlib`, which spares consumer apps duplicate-class errors.

**Evidence:** `tesseract4android/build.gradle:85`-`86` and `:106`. The released 4.12.0 POM also lists `org.jetbrains.kotlin:kotlin-stdlib:2.2.10` at `compile` scope: AGP 9's built-in Kotlin applies the Kotlin plugin, which adds `kotlin-stdlib` to `api`. `gradle.properties:23` sets `kotlin.stdlib.default.dependency=false`, and the locally generated POM and `.module` of both variants then list only annotation 1.3.0; checked 2026-12-11.

**Acceptance:** The published POM and `.module` of both variants list `androidx.annotation:annotation:1.3.0` as their only dependency, at any scope. CI checks it with `tools/check_published_deps.py` after `publishToMavenLocal`.

**Not:** Newer `androidx.annotation` versions: they depend on `kotlin-stdlib`. `android.builtInKotlin=false`: an AGP opt-out that may be removed in a later AGP, where the Kotlin plugin's own switch stays.

**Since:** 2026-12-11 · owner · agreed rewording

### D-R17 · Build JDK

**Rule:** Gradle runs on JDK 21, pinned in `gradle/gradle-daemon-jvm.properties` with `toolchainVersion=21`, and CI and JitPack use the same JDK. Only the build JDK is 21; the bytecode level stays as R16 sets it.

**Why:** A JDK set only in one IDE breaks the build on other machines and in CI (android-app-auditor BUILD-014). The file names no download URL, so a machine without a JDK 21 fails the build instead of fetching one; JitPack therefore names it in `jitpack.yml`.

**Evidence:** `gradle/gradle-daemon-jvm.properties:1`, `.github/workflows/build.yml:29` and `jitpack.yml:2`; `./gradlew --version` reports the daemon JVM as "Compatible with Java 21 … (from gradle/gradle-daemon-jvm.properties)"; checked 2026-12-10. JitPack built `6cfd277ae6` on JDK 21 from `jitpack.yml`, both modules, on 2026-12-11; `4.12.0` had built on its default JDK 17.

**Acceptance:** `gradle/gradle-daemon-jvm.properties` declares `toolchainVersion=21`, `build.yml` sets `java-version: 21`, and `jitpack.yml` names `openjdk21`.

**Since:** 2026-12-10 · claude · built, JitPack added

### D-R18 · Sample app

**Rule:** The `sample` module is kept, builds against the local library module, and is left out of the JitPack build.

**Evidence:** `settings.gradle:2` skips it when `JITPACK` is set; `sample/build.gradle:59` uses `project(':tesseract4android')`; checked 2026-12-10.

**Acceptance:** CI builds `:sample:assembleDebug`, and `jitpack.yml`'s build does not configure `:sample`.

**Since:** 2026-12-10 · owner · agreed rewording

## 4. Bundled libraries

### D-R19 · Bundled library sources

**Rule:** The four bundled libraries below are compiled from source copied into the repository, each with its version, origin and licence recorded in the rows below and its licence file kept beside its source.

**Why:** Copied source is invisible to dependency tools, so it is only kept patched if its version and origin are written down (dependency-auditor DEP-SUP-09).

**Values:**

| Library | Version | Origin | Licence file |
|---|---|---|---|
| Tesseract | 5.5.3 | `github.com/tesseract-ocr/tesseract` | `tesseract/src/LICENSE` |
| Leptonica | 1.87.0 | `github.com/DanBloomberg/leptonica` | `leptonica/src/leptonica-license.txt` |
| libjpeg (IJG) | 9f | `ijg.org` | `libjpeg/src/README` |
| libpng | 1.6.59 | `libpng.org` | `libpng/src/LICENSE` |

**Evidence:** `tesseract/src/VERSION`, `PNG_LIBPNG_VER_STRING` in `libpng/src/png.h:277`, `JVERSION` in `libjpeg/src/jversion.h:12`, `LIBLEPT_MINOR_VERSION` in `leptonica/src/src/allheaders.h:32`, all under `tesseract4android/src/main/cpp`; checked 2026-12-10.

**Acceptance:** Each version in the rows matches its source's own version file and the README's Dependencies list.

**Since:** 2026-12-10 · owner · agreed rewording

### O-R20 · Updating a bundled library

**Rule:** An update to a bundled library lands only with `GoldenOutputTest` passing on `arm64-v8a`. A change it shows in the golden baseline is reviewed and committed in the same PR as the update.

**Why:** The golden baseline shows every pixel, byte and word an update changes, which would otherwise reach consumer apps unseen.

**Evidence:** `GoldenOutputTest.java` and `assets/golden/expected-arm64-v8a.tsv`, added in `2dcb4c8`; checked 2026-12-10.

**Acceptance:** Every PR that changes a version in R19 either leaves `expected-arm64-v8a.tsv` unchanged with the test passing on the OnePlus 6T, or changes it and says in its description which rows changed and why.

**Since:** 2026-12-10 · owner · agreed rewording

### O-R21 · JPEG codec

**Rule:** The bundled JPEG codec is IJG libjpeg.

**Why:** On the October 2026 benchmark libjpeg-turbo 3.2.0 decoded twice as fast (1.7 against 3.5 ms) but read no better (31 of 420 files differed, p = 0.72), and its q90 encodes were 0.36 dB worse.

**Evidence:** `tools/jpegbench/RESULTS.md` on `jpeg-eval` (`4ec78c9`), measured on the OnePlus 6T, 2026-10-12; IJG 10 matched 9f on every file.

**Acceptance:** `tesseract4android/src/main/cpp/libjpeg` holds IJG source, and its `jversion.h` names an IJG release.

**Not:** libjpeg-turbo: faster decoding gave no OCR gain and worse encodes, and its x86 SIMD needs NASM, which the NDK lacks.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R22 · Security advisories

**Rule:** Before each release, the security advisories for every bundled library version in R19 are looked up in OSV and on each library's own site, and a release with a known, unfixed advisory that applies to how the library is used does not ship.

**Why:** Nothing else tracks copied source (R19).

**Acceptance:** The release PR's description lists the four versions and the advisory lookup's date and result.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R23 · Following upstream

**Rule:** Upstream `adaptech-cz/Tesseract4Android` is looked at when it releases a Tesseract or Leptonica update, with no fixed schedule.

**Acceptance:** none: a working practice with no schedule to check.

**Since:** 2026-12-10 · owner · agreed rewording

## 5. Language data

### D-R24 · Traineddata

**Rule:** The AAR ships no traineddata; consumer apps bring their own in a readable `tessdata` directory. Only the instrumented tests bundle `eng` and `osd`.

**Why:** Apps need different languages and model sizes, and an AAR cannot be trimmed by the app.

**Evidence:** `tesseract4android/src/main` has no `assets`; `src/androidTest/assets` holds `eng.traineddata` and `osd.traineddata`; checked 2026-12-10.

**Acceptance:** The released AAR contains no `.traineddata` file.

**Not:** Bundling traineddata in the AAR: every consumer app would carry languages it does not use.

**Since:** 2026-12-10 · owner · agreed rewording

## 6. Testing and CI

### D-R25 · Test plan

**Rule:** Each level below runs as its row says.

**Values:**

| Level | Covers | Rules | Runs |
|---|---|---|---|
| CI build | both variants, all ABIs, the sample, the test APK | R11, R14, R18 | every push to `master` and every PR |
| Instrumented suite | `TessBaseAPITest`, `TessPdfRendererTest`, the Leptonica tests | R06, R07, R10 | by hand on the OnePlus 6T before each release |
| Golden baseline | bundled library output on `arm64-v8a` | R20 | by hand on the OnePlus 6T with every bundled library update and before each release |

**Evidence:** `.github/workflows/build.yml` builds but runs no instrumented test; the golden baseline exists for `arm64-v8a` only; checked 2026-12-10.

**Acceptance:** Each release PR records the instrumented suite's and the golden test's results on the OnePlus 6T.

**Not:** Instrumented tests in CI on an emulator: the golden baseline is per ABI and is kept for `arm64-v8a` only.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R26 · CI workflow security

**Rule:** The CI workflow's token is read-only, and every action is pinned by full commit SHA with its version in a trailing comment. Dependabot proposes updates to those pins.

**Why:** A broad token and a movable action tag let code from outside the repository act on it (ci-cd-auditor CI-PRM-01 and CI-SUP-01).

**Evidence:** `.github/workflows/build.yml:14`-`15` (`permissions`) and `:22`, `:26` and `:31` (checkout v5.1.0, setup-java v5.7.0 and setup-gradle v5.0.2, each the commit its `v5` tag pointed at); `.github/dependabot.yml` covers `github-actions` and `gradle`, with `androidx.annotation` ignored for R16; checked 2026-12-10. Not checked: Dependabot opening a PR. The repository is a fork, and GitHub leaves version updates off on forks until "Dependabot version updates" is enabled under Settings, Advanced Security.

**Acceptance:** `build.yml` sets `permissions: contents: read`, every `uses:` line names a 40-character SHA, and `.github/dependabot.yml` covers `github-actions`.

**Since:** 2026-12-10 · claude · built

## 7. Releases

### O-R27 · Release gate

**Rule:** A version is tagged only when every check below holds. If a release breaks ScanKnifePlus, ScanKnifePlus stays on the previous tag and the fix ships as the next patch version.

**Why:** ScanKnifePlus takes each release by PR, and a broken release must cost it no more than staying one version behind.

**Values:**

| Check | Holds when |
|---|---|
| CI | the build is green on the `master` commit to be tagged |
| Device tests | the instrumented suite and the golden test pass on the OnePlus 6T (R25) |
| Advisories | the lookup in R22 found nothing that blocks |
| Versions | `tesseract4AndroidVersion` in `gradle.properties`, the README's JitPack coordinates and the README's Dependencies list match the build |

**Acceptance:** For every tag after `4.12.0`, its release PR records each check's result.

**Since:** 2026-12-10 · owner · agreed rewording

### O-R28 · Versions and tags

**Rule:** The version lives only in `tesseract4AndroidVersion` in `gradle.properties`. Each release is a bare tag `MAJOR.MINOR.PATCH` (no `v`) on `master`, and the README's JitPack coordinates change in the commit that sets the version. A published tag is never moved or deleted.

**Why:** JitPack builds each version from its tag, so a moved tag would give consumer apps different native code under the same version (dependency-auditor DEP-PIN-04).

**Evidence:** `gradle.properties` sets `4.12.0`, and the fork's tags `4.10.0` to `4.12.0` each match `tesseract4AndroidVersion` at their commit; checked 2026-12-10. The 18 tags up to `4.9.0`, `4.1.1a` among them, are upstream's and predate `gradle.properties`.

**Acceptance:** Each tag from `4.10.0` on equals `tesseract4AndroidVersion` at its commit, and from `4.10.1` on the README's JitPack coordinates name it too. `git ls-remote --tags origin` shows each tag on the commit it was first pushed with.

**Not:** Moving a tag to include a late fix: a new patch version instead.

**Since:** 2026-12-10 · owner · agreed rewording

### O-R29 · How changes land

**Rule:** Every change reaches `master` through a pull request on `haziaferi/Tesseract4Android` that the owner reviews and merges. The release tag goes on after the merge. Claude never pushes to `master` directly.

**Why:** Each change to the library reaches ScanKnifePlus's native code, so each one is reviewed first.

**Evidence:** `master` merges `#1` to `#4` came through pull requests; checked 2026-12-10.

**Acceptance:** `git log --first-parent master` shows only merge commits of pull requests after `7bc2cf0`.

**Since:** 2026-12-10 · owner · agreed rewording

## 8. Research

### D-R30 · The jpeg-eval branch

**Rule:** The `jpeg-eval` branch stays unmerged, as the record of the JPEG, preprocessing and repository-ranking measurements. Rules cite it by commit.

**Evidence:** `origin/jpeg-eval` at `ae9639c` holds `tools/jpegbench/`; checked 2026-12-10.

**Acceptance:** none: a decision to leave a branch alone; R09 and R21 cite its commits.

**Not:** Merging `tools/jpegbench/` into `master`: research scripts would ship with the library's source.

**Since:** 2026-12-10 · owner · agreed rewording

## Acceptance list

- R04 · API compatibility: Between two tags of one major version, no public class, method or constant in `com.googlecode.tesseract.android` or `com.googlecode.leptonica.android` is removed or changes signature, as a diff of the two tags' public declarations shows.
- R05 · Package names: The AAR's `classes.jar` holds the public classes under `com/googlecode/tesseract/android` and `com/googlecode/leptonica/android`, and its manifest's package is `cz.adaptech.tesseract4android`.
- R06 · Threads and stopping: Every row has a test in `TessBaseAPITest`, and they pass on the OnePlus 6T, among them `testStop`, `testRecognize`, `testRecognize_stopBeforeStart`, `testRecognize_stop` and `testStop_fromAnotherThreadWhileProgressIsReported`.
- R07 · Orientation detection: `TessBaseAPITest` passes `testDetectOrientationScript` and `testDetectOrientationScriptAfterRecycle`.
- R08 · Recognition defaults: `TessBaseAPI` sets no Tesseract variable and no page segmentation mode that the caller did not ask for.
- R09 · Preprocessing recipe: The README has a section giving the three steps, the 20 MP cap, and how to map word boxes back to the original image, and its code compiles against the released API.
- R10 · PDF output: `TessPdfRendererTest` passes on the OnePlus 6T.
- R11 · Variants: JitPack lists both artifacts for every tag.
- R12 · Native code in debug builds: The CMake arguments of the debug variant include `-DCMAKE_BUILD_TYPE=Release`.
- R13 · Android versions: `minSdk` is 21, and a search of `tesseract4android/src/main/java` finds no `java.time`, `java.util.stream` or `java.util.function`.
- R14 · ABIs: The released AAR has a `jni/<abi>/` folder for each of the four ABIs.
- R15 · NDK and page size: Every `.so` in the released AAR has all its `LOAD` segments aligned to 16 KB (`0x4000`) or more.
- R16 · Java level and dependencies: The published POM and `.module` of both variants list `androidx.annotation:annotation:1.3.0` as their only dependency, at any scope. CI checks it with `tools/check_published_deps.py` after `publishToMavenLocal`.
- R17 · Build JDK: `gradle/gradle-daemon-jvm.properties` declares `toolchainVersion=21`, `build.yml` sets `java-version: 21`, and `jitpack.yml` names `openjdk21`.
- R18 · Sample app: CI builds `:sample:assembleDebug`, and `jitpack.yml`'s build does not configure `:sample`.
- R19 · Bundled library sources: Each version in the rows matches its source's own version file and the README's Dependencies list.
- R20 · Updating a bundled library: Every PR that changes a version in R19 either leaves `expected-arm64-v8a.tsv` unchanged with the test passing on the OnePlus 6T, or changes it and says in its description which rows changed and why.
- R21 · JPEG codec: `tesseract4android/src/main/cpp/libjpeg` holds IJG source, and its `jversion.h` names an IJG release.
- R22 · Security advisories: The release PR's description lists the four versions and the advisory lookup's date and result.
- R24 · Traineddata: The released AAR contains no `.traineddata` file.
- R25 · Test plan: Each release PR records the instrumented suite's and the golden test's results on the OnePlus 6T.
- R26 · CI workflow security: `build.yml` sets `permissions: contents: read`, every `uses:` line names a 40-character SHA, and `.github/dependabot.yml` covers `github-actions`.
- R27 · Release gate: For every tag after `4.12.0`, its release PR records each check's result.
- R28 · Versions and tags: Each tag from `4.10.0` on equals `tesseract4AndroidVersion` at its commit, and from `4.10.1` on the README's JitPack coordinates name it too. `git ls-remote --tags origin` shows each tag on the commit it was first pushed with.
- R29 · How changes land: `git log --first-parent master` shows only merge commits of pull requests after `7bc2cf0`.
- R31 · Kotlin API: `tesseract4android/src/main` holds no `.kt` file.
- R32 · Online or LLM OCR: The library's merged manifest declares no `INTERNET` permission.
- R34 · eyes-two: The released AAR contains no `libeyes-two.so`.

## Out of scope

### D-R31 · Kotlin API

**Rule:** The library offers no Kotlin, coroutine or Flow API; its API is Java.

**Why:** A Kotlin API would pull `kotlin-stdlib` into every consumer app, which R16 avoids.

**Acceptance:** `tesseract4android/src/main` holds no `.kt` file.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R32 · Online or LLM OCR

**Rule:** The library reads text on the device with Tesseract only, and uses no network service or language model.

**Why:** The library exists to read text with no network.

**Acceptance:** The library's merged manifest declares no `INTERNET` permission.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R33 · Maven Central

**Rule:** Releases are published through JitPack only.

**Why:** JitPack builds from the tag, so publishing needs no signing keys or account.

**Acceptance:** none: the absence of a second channel; R28 covers the JitPack tags.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R34 · eyes-two

**Rule:** The eyes-two library from tess-two is not built or published.

**Why:** No consumer app uses it.

**Acceptance:** The released AAR contains no `libeyes-two.so`.

**Since:** 2026-12-10 · owner · agreed rewording

### D-R35 · Platforms other than Android

**Rule:** The library targets Android only.

**Why:** ScanKnifePlus, the consumer app it is built for, runs only on Android.

**Acceptance:** none: a scope boundary with nothing to check.

**Since:** 2026-12-10 · owner · agreed rewording
