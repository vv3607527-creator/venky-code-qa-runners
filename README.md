# VENKY Code · Phase 7 hosted tests

This repository contains manual GitHub Actions checks for [VENKY Code PR #9](https://github.com/vv3607527-creator/venky-code/pull/9). The test target is the public [6978870 commit](https://github.com/vv3607527-creator/venky-code/tree/69788707a4bb99c02b73a7342e4559118b3f8e29). Credit to VENKY Code and its contributors. The app and its tests remain in the [upstream project](https://github.com/vv3607527-creator/venky-code).

Use the Actions tab to start a check. The workflows run only on standard hosted workers in this public repository. Each worker verifies its checkout and discards the disposable VM after the job. No signing credentials, pairing, human devices, Actions cache, artifact uploads, publishing or deployment steps are used.

## Reading the results

- Apple jobs exercise the original Rust simulator assertions. Each job requires the full set of service, screenshot, accessibility and input checks before starting the test. Additional settling happens outside the measured actions. Preserve the four-second fold and frame requirement in both directions.
- Windows jobs keep native keyboard ownership separate from terminal, registration and WebView2 results. If another window owns input, the foreground test must withhold the keys and stay unresolved.
- Treat unassigned jobs, failed preparation and timed-out workers separately from assertion failures. A simulator pass or a hosted Windows check cannot certify a physical device.

The workflows are intentionally manual. Each check uses the exact candidate SHA. The verification repository's own SHA identifies the test setup.
