# VENKY Code · Phase 7 hosted tests

This repository contains manual GitHub Actions checks for [VENKY Code PR #9](https://github.com/vv3607527-creator/venky-code/pull/9). The test target is the public [6978870 commit](https://github.com/vv3607527-creator/venky-code/tree/69788707a4bb99c02b73a7342e4559118b3f8e29). Credit to VENKY Code and its contributors. The app and its tests remain in the [upstream project](https://github.com/vv3607527-creator/venky-code).

Use the Actions tab to start a check. The workflows run only on standard hosted workers in this public repository. Each worker verifies its checkout and discards the disposable VM after the job. No signing credentials, pairing, human devices, Actions cache, artifact uploads, publishing or deployment steps are used.

## Reading the results

- Apple jobs exercise the original Rust simulator assertions. Each job requires the full set of service, screenshot, accessibility and input checks before starting the test. Additional settling happens outside the measured actions. Preserve the four-second fold and frame requirement in both directions.
- Windows jobs keep native keyboard ownership separate from terminal, registration and WebView2 results. If another window owns input, the foreground test must withhold the keys and stay unresolved.
- Treat unassigned jobs, failed preparation and timed-out workers separately from assertion failures. A simulator pass or a hosted Windows check cannot certify a physical device.

The workflows are intentionally manual. Each check uses the exact candidate SHA. The verification repository's own SHA identifies the test setup.

**[All four live Xcode cases have now passed at least once across the tested runtimes.](FOLLOWUP.md)** The follow-up includes the iPhone agent result, independent foreground checks and the seven package links. Release remains blocked. The older runs below are retained for comparison.

The [display workflow](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/workflows/display.yml) uses Xcode 27.2. Select `agent` for the smaller phone, `max` for the iPhone 18 Pro Max, `fold` for the Duo or `both` for the smaller phone and Duo. Use `hubmax` or `hubfold` to open the bundled Device Hub on the runner after boot and indexing. Select `indexed` or `indexedhub` for the nine-sample Duo startup, respectively without or with Device Hub. Both retain the original boot, load, service and live deadlines. The stock Windows controls use `desktop` and `launcher`.

## Reproducing the checks

The [Windows workflow](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/workflows/windows.yml) builds an unsigned installer in each Windows 11 ARM64 job and verifies the checksum and installed PE architecture. Use `stock` for an unmodified app configuration and the OS foreground guard. Use `recorder` to verify the global registration and shortcut keys within the app. This second build enables a disposable loopback-only WebView2 connection. Both jobs run the project's installer teardown on their own hosts.

The [Apple workflow](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/workflows/apple.yml) uses the standard `xcode-27` image. Its driver checks that the pinned upstream shell script and Rust tree are unchanged. It creates a separate temporary driver and checks that every original line remains in order.

| Apple selection | Scope |
| --- | --- |
| `boot` and `agent` | Ordinary iPhone tests individually on Xcode 27.2 |
| `tap` and `fold` | Duo label and point taps or fold and first frame on 27.1 |
| `latesttap` and `latestfold` | Separate 27.2 Duo runtime with matching Xcode |
| `prioragent` | Agent check with the [earlier AXe 2.3.0 formula](https://github.com/cameroncooke/homebrew-axe/blob/36f8b8e60ce1c15a808c92eb15371679c7fc62a5/Formula/axe.rb) and upstream SHA-256 |
| `quietprior` and `quietphone` | The agent with the load check using AXe 2.3.0 on Xcode 27.2, or the current AXe on Xcode 27.1 with the compatible ordinary-phone inventory |
| `quietagent`, `quietfold` and `quietlatest` | Observe host load before testing the agent, 27.1 fold or 27.2 fold respectively |
| `remaining`, `phones` and `quiet` | The original three outstanding tests, both ordinary-phone cases, or the agent and 27.1 fold with the load check |

The load check precompiles the locked Rust tests before the simulator step, samples the one-minute host load for up to 15 minutes and requires a reading below 10. A worker that never meets the threshold stops before the live case. This threshold is an empirical control from the [earlier comparison](https://github.com/vv3607527-creator/venky-code/actions/runs/52699178762/job/163102659408). It makes no guarantee about hardware performance. The original 55-minute job cap, 25-minute simulator step, 240-second boot, 40-second service checks, 480-second native case, eight-second Settings check and four-second frame assertion remain in force. Warm-up failures stay visible. Failed mandatory checks always block the case.

## Evidence from 30 December 2026 UTC

The app candidate is 0.3.53 at `6978870`. Harness commits belong to this test repository. Results below apply to these particular jobs. Earlier failures remain relevant for stability.

### Windows 11 ARM64

- [Native terminals](https://github.com/vv3607527-creator/venky-code/actions/runs/52698913462) passed all four tests on ARM64 and all four on Server 2022 x64. Both shells opened the canonical workspace, made the tracked edit and reported it through Git. The stalled shell was terminated within the test limit.
- [Recorder](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52699908874/job/163096526816) and [extended shortcut checks](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52701092793/job/163100418679) verified Ctrl+Shift+Space using native registration probes. It was free before installation, occupied while running, free during Record, occupied again after Cancel and free after exit. The independent control chord was available throughout. No global chord was sent. The second run also verified Ctrl+Comma, Escape, Ctrl+K, command filtering, Enter, project form focus, Ctrl+J and terminal focus within the installed WebView2. The project and descendant PowerShell checks passed.
- [Stock installer](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52699908874/job/163096527256) confirmed registration and a single responsive original process and window after the second launch. The active desktop matched, but WWAHost in session 2 kept the keyboard queue. The title-bar hit test withheld the click. No system keystrokes were sent. **Foreground input and global shortcut activation remain unverified.** All three disposable installations ran their normal teardown.

### Xcode

- [Booted phone](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52699560500/job/163095407505) passed in 17.20 seconds on Xcode 27.2 (27B52) with an iPhone 18 Pro Max. The initial AXe load failed. All seven required probes then passed. The native case verified dimensions, screenshots, Home, swipe and successive frames.
- [Duo taps](https://github.com/vv3607527-creator/venky-code/actions/runs/52565915163/job/163078642157) previously passed in 108.08 seconds on this same app commit. The [original assertions](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/src-tauri/src/simulator/duo.rs#L567-L605) check the Settings button, both label and coordinate taps, changed images and the General row.
- [Duo fold on 27.1](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52703370042/job/163107923438) passed the full live test in 106.31 seconds with AXe 2.4.1. Load fell below 10 at 9.79. The first of ten rapid cycles took 4.495 seconds to open. In the subsequent [timed frame checks](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/src-tauri/src/simulator/duo.rs#L626-L634), open took 3.053 seconds including 2.120 seconds to fold, and closed took 1.909 seconds including 1.361 seconds to fold. The [earlier high-load job](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52699560500/job/163095407731) timed out at cycle 8 before the frame assertions.
- [Duo on 27.2](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52703194931/job/163107340840) used the separate iPhone19-4 runtime. The opener took 23.497 seconds and the first close failed to confirm the cover within six seconds. The timed frame checks did not run. The [load-controlled 27.2 host](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52706219561/job/163117198260) never met the readiness threshold. Its last reading was 477.89. The 27.1 result cannot establish 27.2 reliability.
- The [agent on 27.2 and AXe 2.4.1](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52699560500/job/163095407931) reached the live check but did not observe General within the original eight-second window after tapping Settings. The [load-controlled run](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52703370042/job/163107923064) stopped without running the live case at a load of 30.55. The [AXe 2.3.0 comparison](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52703145417/job/163107163935) missed the SpringBoard and screenshot deadlines before live testing.
- On a [second AXe 2.3.0 worker](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52709549459/job/163144778911), the load fell to 9.10 but AXe still missed the Settings accessibility preparation deadline after loading its frameworks. The Home and final accessibility probes passed. The [alternate Xcode 27.1 phone job](https://github.com/vv3607527-creator/venky-code-qa-runners/actions/runs/52709562923/job/163144778391) exceeded the 55-minute job limit. GitHub measured 60 minutes assigned including termination and returned HTTP 404 for its log. Neither job earns a live pass.

### Controls and next checks

The [older phone control](https://github.com/vv3607527-creator/venky-code/actions/runs/52699118209) passed the booted-phone assertion but AXe stopped the Settings tap in the agent case. The [older Duo comparison](https://github.com/vv3607527-creator/venky-code/actions/runs/52699178762/job/163102659408) passed at 3.520 seconds open and 2.196 seconds closed. They use different lockfiles and only inform diagnosis. No candidate pass is inferred from either.

On an isolated interactive Apple silicon host, record the selected runtime and check that the Settings icon and General row are accessible, then repeat the exact [agent case](https://github.com/vv3607527-creator/venky-code/blob/69788707a4bb99c02b73a7342e4559118b3f8e29/src-tauri/src/simulator/tools.rs#L244-L270). Inspect the visible state before retrying a tap with uncertain delivery. Check Duo 27.2 hinge and active display timings separately. For Windows, use a disposable interactive ARM64 machine that owns foreground focus to test physical keystrokes and launcher activation. Keep existing user devices, data and live relay connections outside this test plan.

### Resource use for this follow-up

The [upstream dashboard](https://github.com/vv3607527-creator/venky-code/actions/runs/52725831939) passed at 09:57 UTC. It covers the application branch only. Across both repositories this follow-up used 13 workflow runs and 19 assigned jobs, including comparisons and the dashboard. Nine passed, nine failed and one exceeded its job limit. Six further attempts never received a runner. Total assigned time was 20,091 seconds (334.85 elapsed job-minutes), including failures and overlapping jobs, excluding unassigned attempts and duplicate records carried forward on retries.

GitHub reported zero caches, zero uploaded artifacts and zero deployments in this QA repository. The application repository retained 33 caches (11,014,352,467 bytes) and 75 active artifacts (2,083,280,283 bytes) at the closing check. No purchases or changes to spending settings. Account billing was not verified.
