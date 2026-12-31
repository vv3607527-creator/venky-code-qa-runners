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
# Use the panel source the app actually uses for Duo (simulator/duo.rs).
check = r'''  echo "Checking the active simulator display before the first accessibility request"
  if [[ $family == phone ]]; then
    probe axe-displays axe displays --udid "$id"
    test -s "$RUNNER_TEMP/axe-displays.log"
  else
    # probe() combines stdout and diagnostics. Let devicectl write just its
    # machine-readable result to a separate file, leaving that log intact.
    panel_json="$RUNNER_TEMP/core-displays.json"
    test ! -e "$panel_json"
    probe core-displays xcrun devicectl device info displays --device "$id" --json-output "$panel_json"
    if (( failed != 0 )) || [[ ! -s "$panel_json" ]]; then
      echo "::error::CoreDevice returned no independent screen inventory"
      exit 1
    fi
    python3 - "$panel_json" <<'PY'
import json, sys
rows = [d for d in json.load(open(sys.argv[1]))["result"]["displays"] if d["name"].startswith("LCD")]
active = [d for d in rows if d.get("active") is True]
print("PANELS count", len(rows), "active", len(active), "primary", [d.get("primary") for d in active])
if len(rows) != 2 or len(active) != 1 or len({d["displayId"] for d in rows}) != 2:
    sys.exit("Two distinct LCDs and one active display required")
PY
    # Separate compatibility measurement. AXe does not operate the inner
    # panel. The mandatory AXe describe-ui probe below remains compulsory.
    comparison=0
    bounded 40 axe displays --udid "$id" > "$RUNNER_TEMP/axe-comparison.log" 2>&1 || comparison=$?
    echo "AXE_LAYOUT diagnostic exit=$comparison"
    if grep -Fq "inconsistent screen layout" "$RUNNER_TEMP/axe-comparison.log"; then
      echo "AXE_LAYOUT inconsistent screen layout"
    fi
  fi
  if (( failed != 0 )); then
    echo "::error::Missing settled display. No AX accessibility call or live test."
    exit 1
  fi
'''
driver = driver.replace(anchor, gate + check + anchor, 1)
anchor = '  echo "Case $QA_SIM_CASE; runtime'
require(driver.count(anchor) == 1, "Unexpected selection")
driver = driver.replace(anchor, r'''  python3 - "$RUNNER_TEMP/sim-list.json" "$runtime" <<'PY'
import json,sys
data=json.load(open(sys.argv[1]))
entry=next(r for r in data["runtimes"] if r["identifier"]==sys.argv[2] and r["isAvailable"])
print("RUNTIME", entry["identifier"], "build", entry.get("buildversion", "unreported"))
PY
  if [[ $family == phone ]]; then
    test "$runtime" = com.apple.CoreSimulator.SimRuntime.iOS-27-2
    device_type=$(python3 - "$RUNNER_TEMP/sim-list.json" "$runtime" <<'PY'
import json,os,sys
data=json.load(open(sys.argv[1]))
available={t["identifier"] for t in data["devicetypes"]}
phones={d["name"]:d.get("deviceTypeIdentifier") for d in data["devices"][sys.argv[2]] if d.get("isAvailable")}
profiles = ("iPhone 18 Pro Max",) if os.environ.get("QA_PROFILE") in ("max", "hubmax") else ("iPhone 17e","iPhone 18 Pro")
for name in profiles:
    if phones.get(name) in available:
        print(phones[name])
        break
else:
    sys.exit("Requested phone profile unavailable")
PY
)
  fi
''' + anchor, 1)
anchor = "    probe home-button axe"
require(driver.count(anchor) == 1, "Unexpected Home probe")
driver = driver.replace(anchor, r'''    # AXe 2.4.1 ordinary batch opens the input session even for sleep.
    # Send no input here. Require a successful start before the single Home.
    if (( failed != 0 )); then exit 1; fi
    probe broker-sleep axe batch --udid "$id" --step 'sleep 1'
    if (( failed != 0 )); then exit 1; fi
''' + anchor, 1)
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
  # A cold 27.2 Duo can still be indexing after the first five samples.
  # Compare a nine-sample startup within the same 14-minute first-boot step.
  # The load gate, probe budgets and live test run as before in the next step.
  samples=5
  if [[ $QA_PROFILE == indexed || $QA_PROFILE == indexedhub ]]; then
    test "$family" = duo
    samples=9
  fi
  echo "INDEX_PROFILE observations=$samples"
  for ((sample=1; sample<=samples; sample++)); do
    sleep 60
    /usr/bin/uptime | sed -E 's/^.*load averages?:/Indexing load:/'
    if [[ $samples == 9 ]]; then
      sysctl vm.swapusage
      ps -A -o state= | awk '{n[substr($1,1,1)]++} END {print "SCHED runnable", n["R"]+0, "waiting", n["U"]+0}'
    fi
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
  # Select the original upstream GUI arm only on explicit hosted controls.
  # Keep device selection, indexing, mandatory probes and case identical.
  case "$QA_PROFILE" in
    hubmax|hubfold|indexedhub)
      if [[ $QA_PROFILE == hubmax ]]; then test "$family" = phone; else test "$family" = duo; fi
      test -d "${developer%/Contents/Developer}/Contents/Applications/DeviceHub.app"
      LAB=sim-isolated
      echo "HOST_UI selected the bundled Xcode Device Hub on this worker"
      ;;
  esac
  echo "RESUME_STAGE matched Xcode and previously booted $family"
''' + driver[where:]
require('  trap cleanup EXIT' in second, "No cleanup")
for filename, code in (("boot.sh", first), ("verify.sh", second)):
    path = tmp / filename
    with path.open("x") as handle:
        handle.write(code)
    subprocess.run(["bash", "-n", str(path)], check=True)
print("Original boot, service and live deadlines retained. No AXe reads during indexing.")
