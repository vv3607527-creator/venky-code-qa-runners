#!/usr/bin/env python3
"""Stage the upstream boot once and delay AXe until its displays are readable."""
from pathlib import Path
import os, subprocess, sys

def require(ok, error):
    if not ok:
        sys.exit(error)

tmp = Path(os.environ["RUNNER_TEMP"])
require(os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and os.environ.get("RUNNER_OS") == "macOS"
        and os.environ.get("RUNNER_ARCH") == "ARM64"
        and os.environ.get("GITHUB_REPOSITORY") == "vv3607527-creator/venky-code-qa-runners"
        and os.environ.get("QA_REQUIRE_QUIET") == "true"
        and os.environ.get("QA_SIM_CASE") in ("live_agent_loop_sees_points_and_acts",
            "live_duo_folds_shows_both_displays_and_taps_the_inner_one"), "Unexpected host or case")
source = Path("scripts/qa/tool-tests.sh").read_text()
driver = (tmp / "phase7-sim.sh").read_text()
# The original 15-minute load observation must complete before first display
# discovery. Never call AXe accessibility on a screen that is still starting.
start = driver.index("  python3 - <<'PY'\nimport os, sys, time\nend = time.monotonic() + 900")
end = driver.index("  selected_booted() {", start)
gate = driver[start:end]
driver = driver[:start] + driver[end:]
anchor = "  # First launch loads the AXe frameworks."
require(driver.count(anchor) == 1, "Unexpected warm-up location")
check = r'''  echo "Checking the active simulator display before the first accessibility request"
  probe axe-displays axe displays --udid "$id"
  if (( failed != 0 )) || [[ ! -s "$RUNNER_TEMP/axe-displays.log" ]]; then
    echo "::error::Missing settled display. No AX accessibility call or live test."
    exit 1
  fi
'''
driver = driver.replace(anchor, gate + check + anchor, 1)
# Preserve every upstream line, in order, including its own strict activation,
# screenshot, AXe, display, resolver, native helper, and failure checks.
lines = iter(driver.splitlines())
require(all(line in lines for line in source.splitlines()), "Missing upstream lines")
where = driver.index("  # Xcode 27 can provide Device Hub")
require(driver[:where].count('bounded 240 xcrun simctl bootstatus "$id" -b || failed=1') == 1,
        "Review boot guard")
require("axe describe-ui" not in driver[:where], "Unexpected AX read before probe")
# Only the original runner and this one fresh, matched simulator are used.
# Save a fixed list of variables, never the environment or workflow tokens.
first = driver[:where] + r'''
  if (( failed != 0 )); then echo "::error::Boot failed"; exit 1; fi
  [[ "$id" =~ ^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$ ]]
  umask 077
  {
    declare -p id developer family DEVELOPER_DIR failed
    if [[ $family == duo ]]; then declare -p test_id test_exe; fi
  } > "$RUNNER_TEMP/boot-state.sh"
  echo "BOOT_STAGE original boot passed. Observe guest indexing without AXe."
  for sample in 1 2 3 4 5; do
    sleep 60
    /usr/bin/uptime | sed -E 's/^.*load averages?:/Indexing load:/'
  done
  # The next stage reinstalls the original EXIT handler on this same host.
  trap - EXIT
  exit 0
fi
'''
# Re-enter only the selected simulator arm. Other lab arms stay unreachable.
second = r'''#!/usr/bin/env bash
set -euo pipefail
[[ $RUNNER_ENVIRONMENT == github-hosted && $RUNNER_OS == macOS && $LAB == sim-headless ]]
test -s "$RUNNER_TEMP/boot-state.sh"
if [[ $RUNNER_OS == macOS ]]; then
''' + source[source.index('  bounded() {'):source.index('  developer=${DEVELOPER_DIR')] + source[source.index("  cleanup() {"):source.index("  trap cleanup EXIT")] + r'''
  source "$RUNNER_TEMP/boot-state.sh"
  trap cleanup EXIT
  test "$failed" = 0
  test "$DEVELOPER_DIR" = "/Applications/Xcode_27.2.app/Contents/Developer"
  [[ "$family" == phone || "$family" == duo ]]
  echo "RESUME_STAGE matched Xcode and previously booted $family"
''' + driver[where:]
require('  trap cleanup EXIT' in second, "No cleanup")
for filename, code in (("boot.sh", first), ("verify.sh", second)):
    path = tmp / filename
    with path.open("x") as handle:
        handle.write(code)
    subprocess.run(["bash", "-n", str(path)], check=True)
print("Original boot, service and live deadlines retained. No AXe reads during indexing.")
