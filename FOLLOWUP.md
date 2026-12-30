# Phase 7 native verification · 30 December 2026 UTC

**All four live Apple cases have passed at least once across the tested runtimes. Production remains blocked.** The results below distinguish a simulator or desktop that could not start a test from a failed assertion in VENKY Code. [Earlier hosted results](README.md) include the three original Apple cases that passed at least once and Windows terminal and registration evidence.

## Source and scope

[Draft PR #9](https://github.com/vv3607527-creator/venky-code/pull/9) tests VENKY Code 0.3.53 on `codex/phase7-verification-47ad804` at [6978870](https://github.com/vv3607527-creator/venky-code/commit/69788707a4bb99c02b73a7342e4559118b3f8e29). The branch is 17 commits ahead and zero behind [main](https://github.com/vv3607527-creator/venky-code/commit/47ad8049e02330388fad899f03a9ec5d47ac00bf). Its [diff against the PR #7 base](https://github.com/vv3607527-creator/venky-code/compare/c4938c3ab76edbb1d2c698420fd45a01bf72019e...69788707a4bb99c02b73a7342e4559118b3f8e29) covers 12 files in three commits. Only the QA repository received follow-up changes. The native jobs used disposable public GitHub hosts with synthetic data. Personal installations, live authentication and relay sessions were excluded.

## Windows 11 ARM64

Two independent jobs built unsigned installers using the stock app configuration on image `20261213.244.1`. Both installed, launched and registered Ctrl+Shift+Space. Both failed the foreground requirement and verified teardown. No title-bar click or system keystroke was delivered.

| Job | What the worker observed |
| --- | --- |
| [Independent control](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52727090442/job/163187001936) | A VENKY Code button and an independent WinForms text field both reported local focus. All 25 points sampled inside each window resolved to the foreground window owned by WWAHost. This also happened when the app was maximized and restored. Both windows were visible and uncloaked. |
| [Stock quick launcher](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52728778489/job/163192712910) | UI Automation verified the shortcut in Settings, opened the separate native launcher through Settings, checked automatic and requested prompt focus, closed it and returned to the workspace. WWAHost in session 2 retained the active input queue across all samples. No global shortcut was pressed. |

The independent control reproduced the same obstruction. A local focus indicator cannot certify system keyboard delivery. Run the Windows workflow with `desktop` and `launcher` on a newer image. For full proof use an authorized, disposable interactive ARM64 host and require the app to own both the foreground window and keyboard queue before testing system input and global activation.

## Xcode 27.2

The [display workflow](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/workflows/display.yml) uses standard Apple silicon workers with Xcode 27.2 (27B52). It checks source integrity, precompiles the pinned test binary and waits through five minutes of guest indexing before the load check. Each preflight here requires one-minute load below 10, all original service checks and successful mandatory input. The upstream deadlines stay at 240 seconds for boot, 40 seconds per service, 480 seconds for the case, eight seconds for General and four seconds from fold to first frame in each direction.

### Initial display checks

- [iPhone 18 Pro Max](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52726798700/job/163186025661) reached load 6.96. AXe 2.4.1 discovered the screen in four seconds. The first optional accessibility warm-up failed. Settings then exposed two General markers. The required Home command exited 1 after nine seconds and reported possible partial input. The next read showed Home, but the test stopped before the agent case. No uncertain input was repeated.
- [Duo](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52726798700/job/163186026241) passed 29 simulator unit tests and prepared the signed simulator helper. At load 9.16 AXe reported an inconsistent screen layout. This additional preflight failed before the live test on the iOS 27.2 iPhone19-4 runtime.

### Input broker and dual display checks

The [second setup](https://github.com/vv3607527-creator/venky-code-qa-runners/blob/0407653708c65b1fbae23f83dec111198f23a402/stage.py) selects an available smaller phone. An [AXe sleep-only batch](https://github.com/cameroncooke/AXe/blob/v2.4.1/Sources/AXe/Commands/Batch.swift#L181-L195) starts the input session before the required Home command without sending a tap or key. On Duo, [VENKY Code](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/src-tauri/src/simulator/duo.rs) reads the panels through CoreDevice. This setup requires two distinct LCDs and one active panel. It records the extra AXe layout comparison independently. The original AXe accessibility, CoreDevice, native helper and live assertions are still mandatory.

- **[iPhone 17e passed](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52774346055/job/163346914910)** in 25.42 seconds on iOS 27.2 build 24B8117, AXe 2.4.1 and a one-minute host load of 9.01. Broker preparation took 13 seconds, then the Home probe passed in one second. The [original Rust test](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/src-tauri/src/simulator/tools.rs#L244-L270) verified point-sized imagery, Home, the Settings label tap, the resulting screenshot, General under the eight-second check, and return to Home. The unchanged source check passed. Its [Duo sibling](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52774346055/job/163346915877) never acquired a runner. GitHub shows the combined workflow as failed despite this individual success.
- The [Duo-only assignment](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52779636507) and [18 Pro Max control](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52780471017) await results. No credit is assigned to either pending test.

## Related checks on the candidate

[CI](https://github.com/vv3607527-creator/venky-code/actions/runs/52546586615) passed TypeScript, builds, 169 Node tests, 65 release tests, one SVG fixture and strict Clippy. Linux Rust passed 1,421 tests with 58 ignored. The [completed browser matrix](https://github.com/vv3607527-creator/venky-code/actions/runs/52546864980/attempts/3) had 1,722 first-attempt test passes and one expected skip across 12 jobs. Earlier attempts lacked an Apple worker. The [audit](https://github.com/vv3607527-creator/venky-code/actions/runs/52558944671) cleared the high and critical gate. Four moderate mobile npm entries and a medium glib finding remain in the [security review](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/docs/qa-security.md). These are prior checks on the same source, excluded from this follow-up's runner time.

## Seven development packages

All seven [verified development artifacts](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/job/162438232324) remained active in GitHub's inventory on 30 December. The seven ZIP archives total 313,639,019 bytes. This follow-up rechecked metadata only. The [package source](https://github.com/vv3607527-creator/venky-code/compare/73165ad04fca77c32cb28fb3f9d996daab5a48f2...69788707a4bb99c02b73a7342e4559118b3f8e29) differs from the test candidate only in QA tooling, documentation and tests. The payload sizes and SHA-256 values below come from the [original package verification](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/docs/qa-phase7.md). GitHub sign-in may be needed for downloads.

| Platform | Payload and signing | Payload bytes | Payload SHA-256 | Created UTC | Expires UTC |
| --- | --- | ---: | --- | --- | --- |
| [Windows x64](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18137272163) | `VENKY-Windows-x64-setup.exe`<br>NSIS, unsigned | 16,763,630 | `c0f6a20eb56ac14159312bff56e1f21f40d97f9bfa42a200822263907458380e` | 2026-12-29 10:48:49 | 2027-01-03 10:48:48 |
| [Windows ARM64](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18136862590) | `VENKY-Windows-arm64-setup.exe`<br>NSIS, unsigned | 15,576,825 | `6fc10d57038fc5c714e78dcf48925d458ab7e1c7e71b3f064ce69bb88c41358a` | 2026-12-29 10:49:58 | 2027-01-03 10:49:56 |
| [Android ARM64](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18136719356) | `VENKY-Android-arm64-development.apk`<br>APK v2, Android Debug | 52,718,450 | `a15825590b319ee977fcc7dda1d91eba54f3629703a42e6153b45f1f0fa6f54c` | 2026-12-29 10:55:54 | 2027-01-03 10:55:52 |
| [Linux x64](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18138400600) | `VENKY-Linux-x86_64.AppImage`<br>AppImage, unsigned | 104,782,328 | `7ddae1913f6665bbab4e90ffa0ffcb7e471e319d8261e432e0306185b8756df5` | 2026-12-29 10:49:02 | 2027-01-03 10:48:59 |
| [Linux ARM64](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18138670149) | `VENKY-Linux-aarch64.AppImage`<br>AppImage, unsigned | 99,584,520 | `de00c1779c471df6a677f94fede0199f75d980a4ce16a2fd41634737471e57d6` | 2026-12-29 10:49:52 | 2027-01-03 10:49:49 |
| [macOS Intel](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18137194379) | `VENKY-macOS-x64.dmg`<br>DMG, ad-hoc app, on hold | 28,956,749 | `4cfe9307443f3cae58dac9b51326ba6711b33c93ec7e877552e6995178731b75` | 2026-12-29 10:55:15 | 2027-01-03 10:55:09 |
| [macOS Apple silicon](https://github.com/vv3607527-creator/venky-code/actions/runs/52503511373/artifacts/18137261537) | `VENKY-macOS-arm64.dmg`<br>DMG, ad-hoc app, on hold | 27,641,490 | `1fa520aa0eaafefc4e89f64311c0c0397fe678c93cefd0fbbd9f05d4381c1630` | 2026-12-29 10:46:15 | 2027-01-03 10:46:12 |

Use separate Windows, Linux or Android hardware for any authorized physical QA. Hold both Mac downloads because of the recorded XProtect and distribution diagnostics. Authentication, pairing in a separate staging environment and production signing still require owner-controlled resources. See the [manual checks](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/docs/qa-phase7-manual.md). No merge, deployment or release was performed.
